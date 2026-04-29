from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_cors import CORS
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    CORS(app)
    
    from app.routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/api/auth')
    
    from app.routes.sports import sports as sports_blueprint
    app.register_blueprint(sports_blueprint, url_prefix='/api/sports')
    
    from app.routes.registrations import registrations as registrations_blueprint
    app.register_blueprint(registrations_blueprint, url_prefix='/api/registrations')
    
    from app.routes.coach import coach as coach_blueprint
    app.register_blueprint(coach_blueprint, url_prefix='/api/coach')
    
    return app

from app.models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
