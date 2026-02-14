from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, current_user, login_required
from app import db, mail
from app.models import User
from app.forms import LoginForm, RegistrationForm
from itsdangerous import URLSafeTimedSerializer
from flask_mail import Message
import os
from flask import Blueprint

auth = Blueprint('auth', __name__)

def generate_verification_token(email):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt=os.environ.get('SECURITY_PASSWORD_SALT', 'email-verify-salt'))

def confirm_verification_token(token, expiration=3600):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(
            token,
            salt=os.environ.get('SECURITY_PASSWORD_SALT', 'email-verify-salt'),
            max_age=expiration
        )
    except:
        return False
    return email

def send_verification_email(user):
    token = generate_verification_token(user.email)
    confirm_url = url_for('auth.verify_email', token=token, _external=True)
    html = render_template('auth/verify_email_email.html', confirm_url=confirm_url, user=user)
    subject = "Please confirm your email"
    msg = Message(subject, recipients=[user.email], html=html)
    mail.send(msg)

def notify_admin_new_user(user):
    admin_email = os.environ.get('ADMIN_EMAIL')
    if admin_email:
        subject = f"New User Signup: {user.username}"
        html = render_template('auth/admin_notification_email.html', user=user)
        msg = Message(subject, recipients=[admin_email], html=html)
        mail.send(msg)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        try:
            send_verification_email(user)
            flash('A verification email has been sent to your email address.', 'info')
        except Exception as e:
            flash('Error sending verification email. Please contact admin.', 'danger')
            print(f"Mail error: {e}")

        return redirect(url_for('auth.login'))
    return render_template('auth/register.html', title='Register', form=form)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('auth.login'))

        if not user.email_verified:
            flash('Please verify your email first.', 'warning')
            return redirect(url_for('auth.login'))

        if not user.is_approved:
            flash('Your account is pending admin approval.', 'warning')
            return redirect(url_for('auth.login'))

        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        return redirect(next_page) if next_page else redirect(url_for('main.index'))
    return render_template('auth/login.html', title='Sign In', form=form)

@auth.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@auth.route('/verify-email/<token>')
def verify_email(token):
    email = confirm_verification_token(token)
    if not email:
        flash('The verification link is invalid or has expired.', 'danger')
        return redirect(url_for('auth.login'))

    user = User.query.filter_by(email=email).first_or_404()
    if user.email_verified:
        flash('Email already verified. Please wait for admin approval.', 'info')
    else:
        user.email_verified = True
        db.session.commit()
        try:
            notify_admin_new_user(user)
        except Exception as e:
            print(f"Failed to notify admin: {e}")
        flash('Your email has been verified! An admin has been notified to approve your account.', 'success')
    return redirect(url_for('auth.login'))
