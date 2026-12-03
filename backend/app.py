from flask import Flask
from extensions import db, security, cache
from models import User, Role, StaffProfile, Trek, Booking
from flask_security import SQLAlchemyUserDatastore
import uuid
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.staff import staff_bp
from routes.user import user_bp
from routes.agent import agent_bp
from flask_security.utils import hash_password
from flask_cors import CORS
from config import Config
from celery import Celery, Task


def celery_init_app(app: Flask) -> Celery:
    class FlaskTask(Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery_app = Celery(app.name, task_cls=FlaskTask)
    celery_app.config_from_object(app.config, namespace='CELERY')
    celery_app.set_default()
    app.extensions['celery'] = celery_app
    return celery_app

def create_app(config=None):
    app = Flask(__name__)

    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

    app.config.from_object(Config)
    if config:
        app.config.update({k: v for k, v in config.items() if v is not None})

    app.config['SQLALCHEMY_DATABASE_URI'] = app.config.get('SQLALCHEMY_DATABASE_URI') or 'sqlite:///trekking.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = app.config.get('SQLALCHEMY_TRACK_MODIFICATIONS', False)
    app.config['SECRET_KEY'] = app.config.get('SECRET_KEY') or 'super-secret-key'
    app.config['SECURITY_PASSWORD_SALT'] = app.config.get('SECURITY_PASSWORD_SALT') or 'super-secret-salt'
    app.config['SECURITY_TOKEN_AUTHENTICATION_HEADER'] = app.config.get('SECURITY_TOKEN_AUTHENTICATION_HEADER') or 'Authentication-Token'

    db.init_app(app)
    cache.init_app(app)

    celery_init_app(app)

    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, user_datastore)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(agent_bp)

    with app.app_context():
        db.create_all()

        if not user_datastore.find_role('Admin'):
            user_datastore.create_role(name='Admin', description='Superuser')
        if not user_datastore.find_role('Staff'):
            user_datastore.create_role(name='Staff', description='Trek Manager')
        if not user_datastore.find_role('Trekker'):
            user_datastore.create_role(name='Trekker', description='Standard User')
            
        if not user_datastore.find_user(email='admin@trekking.com'):
            user_datastore.create_user(
                email='admin@trekking.com',
                username='admin',
                password=hash_password('adminpassword'),
                roles=['Admin'],
                fs_uniquifier=uuid.uuid4().hex,
                active=True
            )
        db.session.commit()

    return app

app = create_app()
celery_app = app.extensions['celery']  

if __name__ == '__main__':
    app.run(debug=True)