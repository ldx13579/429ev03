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
    
    from app.routes.results import results as results_blueprint
    app.register_blueprint(results_blueprint, url_prefix='/api/results')
    
    from app.routes.standings import standings as standings_blueprint
    app.register_blueprint(standings_blueprint, url_prefix='/api/standings')
    
    from app.routes.announcements import announcements as announcements_blueprint
    app.register_blueprint(announcements_blueprint, url_prefix='/api/announcements')
    
    from app.routes.messages import messages as messages_blueprint
    app.register_blueprint(messages_blueprint, url_prefix='/api/messages')
    
    from app.routes.declarations import declarations as declarations_blueprint
    app.register_blueprint(declarations_blueprint, url_prefix='/api/declarations')
    
    from app.routes.checkin import checkin as checkin_blueprint
    app.register_blueprint(checkin_blueprint, url_prefix='/api/checkin')
    
    from app.routes.team_registrations import team_registrations as team_registrations_blueprint
    app.register_blueprint(team_registrations_blueprint, url_prefix='/api/team-registrations')
    
    return app

from app.models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
