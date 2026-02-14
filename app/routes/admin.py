from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import User, Event, Comment, Page, ContactSubmission
from app.forms import EventForm, PageForm
from app.utils import download_image
from functools import wraps
from datetime import datetime
from flask import Blueprint

admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin.route('/')
@login_required
@admin_required
def dashboard():
    user_count = User.query.count()
    pending_users = User.query.filter_by(is_approved=False).count()
    event_count = Event.query.count()
    contact_count = ContactSubmission.query.count()
    return render_template('admin/dashboard.html',
                           user_count=user_count,
                           pending_users=pending_users,
                           event_count=event_count,
                           contact_count=contact_count)

# User Management
@admin.route('/users')
@login_required
@admin_required
def manage_users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@admin.route('/users/approve/<int:user_id>')
@login_required
@admin_required
def approve_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_approved = True
    db.session.commit()
    flash(f'User {user.username} approved.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/users/promote/<int:user_id>')
@login_required
@admin_required
def promote_user(user_id):
    user = User.query.get_or_404(user_id)
    user.is_admin = True
    db.session.commit()
    flash(f'User {user.username} promoted to admin.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin.route('/users/delete/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user == current_user:
        flash('You cannot delete yourself!', 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin.manage_users'))

# Contact Submissions
@admin.route('/contacts')
@login_required
@admin_required
def view_contacts():
    contacts = ContactSubmission.query.order_by(ContactSubmission.created_at.desc()).all()
    return render_template('admin/contacts.html', contacts=contacts)

# Comment Moderation
@admin.route('/comments')
@login_required
@admin_required
def manage_comments():
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return render_template('admin/comments.html', comments=comments)

@admin.route('/comments/toggle/<int:comment_id>')
@login_required
@admin_required
def toggle_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    comment.is_hidden = not comment.is_hidden
    db.session.commit()
    flash(f'Comment visibility updated.', 'success')
    return redirect(url_for('admin.manage_comments'))

# Event Management
@admin.route('/events')
@login_required
@admin_required
def manage_events():
    events = Event.query.order_by(Event.start_time.desc()).all()
    return render_template('admin/events.html', events=events)

@admin.route('/events/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_event():
    form = EventForm()
    if form.validate_on_submit():
        try:
            start_time = datetime.strptime(form.start_time.data, '%Y-%m-%d %H:%M')
            end_time = datetime.strptime(form.end_time.data, '%Y-%m-%d %H:%M')
        except ValueError:
            flash('Invalid date format. Please use YYYY-MM-DD HH:MM', 'danger')
            return render_template('admin/event_form.html', form=form, title="Create Event")

        event = Event(
            title=form.title.data,
            description=form.description.data,
            start_time=start_time,
            end_time=end_time,
            address=form.address.data,
            image_url=form.image_url.data
        )

        if event.image_url:
            local_path = download_image(event.image_url, 'events')
            if local_path:
                event.image_path = local_path
            else:
                flash('Could not download image from URL. Using placeholder if available.', 'warning')

        db.session.add(event)
        db.session.commit()
        flash('Event created successfully!', 'success')
        return redirect(url_for('admin.manage_events'))
    return render_template('admin/event_form.html', form=form, title="Create Event")

@admin.route('/events/edit/<int:event_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
    form = EventForm(obj=event)
    if request.method == 'GET':
        form.start_time.data = event.start_time.strftime('%Y-%m-%d %H:%M')
        form.end_time.data = event.end_time.strftime('%Y-%m-%d %H:%M')

    if form.validate_on_submit():
        try:
            event.start_time = datetime.strptime(form.start_time.data, '%Y-%m-%d %H:%M')
            event.end_time = datetime.strptime(form.end_time.data, '%Y-%m-%d %H:%M')
        except ValueError:
            flash('Invalid date format. Please use YYYY-MM-DD HH:MM', 'danger')
            return render_template('admin/event_form.html', form=form, title="Edit Event")

        event.title = form.title.data
        event.description = form.description.data
        event.address = form.address.data

        if form.image_url.data != event.image_url:
            event.image_url = form.image_url.data
            if event.image_url:
                local_path = download_image(event.image_url, 'events')
                if local_path:
                    event.image_path = local_path

        db.session.commit()
        flash('Event updated successfully!', 'success')
        return redirect(url_for('admin.manage_events'))
    return render_template('admin/event_form.html', form=form, title="Edit Event", event=event)

@admin.route('/events/delete/<int:event_id>', methods=['POST'])
@login_required
@admin_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted.', 'success')
    return redirect(url_for('admin.manage_events'))

# Page Management
@admin.route('/pages')
@login_required
@admin_required
def manage_pages():
    pages = Page.query.all()
    return render_template('admin/pages.html', pages=pages)

@admin.route('/pages/create', methods=['GET', 'POST'])
@login_required
@admin_required
def create_page():
    form = PageForm()
    if form.validate_on_submit():
        page = Page(
            title=form.title.data,
            slug=form.slug.data,
            content=form.content.data,
            is_static=form.is_static.data
        )
        db.session.add(page)
        db.session.commit()
        flash('Page created successfully!', 'success')
        return redirect(url_for('admin.manage_pages'))
    return render_template('admin/page_form.html', form=form, title="Create Page")

@admin.route('/pages/edit/<int:page_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_page(page_id):
    page = Page.query.get_or_404(page_id)
    form = PageForm(obj=page)
    if form.validate_on_submit():
        page.title = form.title.data
        page.slug = form.slug.data
        page.content = form.content.data
        page.is_static = form.is_static.data
        db.session.commit()
        flash('Page updated successfully!', 'success')
        return redirect(url_for('admin.manage_pages'))
    return render_template('admin/page_form.html', form=form, title="Edit Page", page=page)

@admin.route('/pages/delete/<int:page_id>', methods=['POST'])
@login_required
@admin_required
def delete_page(page_id):
    page = Page.query.get_or_404(page_id)
    db.session.delete(page)
    db.session.commit()
    flash('Page deleted.', 'success')
    return redirect(url_for('admin.manage_pages'))
