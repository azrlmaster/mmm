import click
from flask.cli import with_appcontext
from app.models import User
from app import db

def register_commands(app):
    @app.cli.command("create-admin")
    @click.argument("username")
    @click.argument("email")
    @click.argument("password")
    @with_appcontext
    def create_admin(username, email, password):
        """Create an admin user."""
        user = User(username=username, email=email, is_admin=True, is_approved=True, email_verified=True)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Admin user {username} created successfully.")
