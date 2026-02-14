import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_mail import Mail
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
migrate = Migrate()
mail = Mail()

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key')

    # DB Configuration
    if os.environ.get('SQLALCHEMY_DATABASE_URI'):
        app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('SQLALCHEMY_DATABASE_URI')
    else:
        db_host = os.environ.get('DB_HOST', 'localhost')
        db_user = os.environ.get('DB_USER', 'root')
        db_pass = os.environ.get('DB_PASSWORD', '')
        db_name = os.environ.get('DB_NAME', 'mmm_db')
        app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}/{db_name}"

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Mail Configuration
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True') == 'True'
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER')

    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static/uploads')

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)

    from app import models

    from app.routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    from app.routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint)

    from app.routes.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')

    from app.commands import register_commands
    register_commands(app)

    # Inject brand variables into all templates
    @app.context_processor
    def inject_brand():
        return {
            'site_name': os.environ.get('SITE_NAME', 'MMM'),
            'site_tagline': os.environ.get('SITE_TAGLINE', ''),
            'primary_color': os.environ.get('PRIMARY_COLOR', '#007bff'),
            'secondary_color': os.environ.get('SECONDARY_COLOR', '#6c757d'),
            'highlight_color': os.environ.get('HIGHLIGHT_COLOR', '#ffc107'),
            'logo_url': os.environ.get('LOGO_URL', ''),
            'facebook_url': os.environ.get('FACEBOOK_URL', '#'),
            'twitter_url': os.environ.get('TWITTER_URL', '#'),
            'linkedin_url': os.environ.get('LINKEDIN_URL', '#'),
            'instagram_url': os.environ.get('INSTAGRAM_URL', '#')
        }

    return app
