from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import current_user, login_required
from app import db, mail
from app.models import Event, User, Comment, ContactSubmission, Page
from app.forms import EditProfileForm, ContactForm
from app.utils import download_image
from flask_mail import Message
from datetime import datetime, timezone
import calendar
import os

main = Blueprint('main', __name__)

@main.route('/')
def index():
    upcoming_events = Event.query.filter(Event.start_time >= datetime.now(timezone.utc)).order_by(Event.start_time.asc()).limit(3).all()
    return render_template('main/index.html', upcoming_events=upcoming_events)

@main.route('/events')
def events():
    view = request.args.get('view', 'list')
    now = datetime.now(timezone.utc)

    if view == 'calendar':
        year = int(request.args.get('year', now.year))
        month = int(request.args.get('month', now.month))

        cal = calendar.Calendar(calendar.SUNDAY)
        month_days = cal.monthdayscalendar(year, month)
        month_name = calendar.month_name[month]

        # Get events for this month
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)

        month_events = Event.query.filter(Event.start_time >= start_date, Event.start_time < end_date).all()

        # Map events to days
        events_by_day = {}
        for event in month_events:
            day = event.start_time.day
            if day not in events_by_day:
                events_by_day[day] = []
            events_by_day[day].append(event)

        return render_template('main/calendar.html',
                               month_days=month_days,
                               month_name=month_name,
                               year=year,
                               month=month,
                               events_by_day=events_by_day)
    else:
        all_events = Event.query.order_by(Event.start_time.asc()).all()
        return render_template('main/events.html', events=all_events)

@main.route('/event/<int:event_id>', methods=['GET', 'POST'])
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    if request.method == 'POST':
        if not current_user.is_authenticated:
            flash('You must be logged in to comment.', 'warning')
            return redirect(url_for('auth.login'))

        content = request.form.get('content')
        if content:
            comment = Comment(content=content, event_id=event.id, user_id=current_user.id)
            db.session.add(comment)
            db.session.commit()
            flash('Comment added!', 'success')
            return redirect(url_for('main.event_detail', event_id=event.id))

    comments = Comment.query.filter_by(event_id=event.id, is_hidden=False).order_by(Comment.created_at.desc()).all()
    return render_template('main/event_detail.html', event=event, comments=comments)

@main.route('/members')
def members():
    members = User.query.filter_by(is_approved=True, show_on_member_list=True).all()
    return render_template('main/members.html', members=members)

@main.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    form = EditProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.phone = form.phone.data
        current_user.website = form.website.data
        current_user.linkedin_url = form.linkedin_url.data
        current_user.bio = form.bio.data
        current_user.show_on_member_list = form.show_on_member_list.data

        if form.profile_image_url.data != current_user.profile_image_url:
            current_user.profile_image_url = form.profile_image_url.data
            if current_user.profile_image_url:
                local_path = download_image(current_user.profile_image_url, 'members')
                if local_path:
                    current_user.profile_image_path = local_path

        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('main.profile'))
    return render_template('main/profile.html', form=form)

@main.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        submission = ContactSubmission(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )
        db.session.add(submission)
        db.session.commit()

        # Send email
        admin_email = os.environ.get('ADMIN_EMAIL')
        if admin_email:
            msg = Message(f"Contact Form: {form.subject.data}",
                          recipients=[admin_email],
                          body=f"From: {form.name.data} ({form.email.data})\n\n{form.message.data}")
            try:
                mail.send(msg)
            except:
                pass # Fail silently for now

        flash('Thank you for your message. We will get back to you soon!', 'success')
        return redirect(url_for('main.contact'))
    return render_template('main/contact.html', form=form)

@main.route('/<path:slug>')
def dynamic_page(slug):
    page = Page.query.filter_by(slug=slug).first_or_404()
    return render_template('main/page.html', page=page)
