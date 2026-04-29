from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    name = db.Column(db.String(64), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'athlete' or 'coach'
    unit = db.Column(db.String(100), nullable=False)  # 单位/学校/部门
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    registrations = db.relationship('Registration', backref='athlete', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'name': self.name,
            'role': self.role,
            'unit': self.unit
        }

class Sport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # 田径、游泳、球类等
    max_participants = db.Column(db.Integer, nullable=False)
    event_time = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(100))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    version = db.Column(db.Integer, default=0, nullable=False)  # 乐观锁版本号
    
    registrations = db.relationship('Registration', backref='sport', lazy='dynamic')
    
    def current_participants(self):
        return Registration.query.filter_by(
            sport_id=self.id,
            status='confirmed'
        ).count()
    
    def is_full(self):
        return self.current_participants() >= self.max_participants
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'max_participants': self.max_participants,
            'current_participants': self.current_participants(),
            'is_full': self.is_full(),
            'event_time': self.event_time.strftime('%Y-%m-%d %H:%M') if self.event_time else None,
            'location': self.location,
            'description': self.description
        }

class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sport_id = db.Column(db.Integer, db.ForeignKey('sport.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled, rejected
    registration_number = db.Column(db.String(20), unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'sport_id', name='_user_sport_uc'),)
    
    def generate_registration_number(self):
        if not self.registration_number and self.status == 'confirmed':
            year = datetime.utcnow().year
            user = User.query.get(self.user_id)
            unit_initial = ''.join([c[0] for c in user.unit.split() if c]) if user.unit else 'XX'
            count = Registration.query.filter_by(status='confirmed').count() + 1
            self.registration_number = f"{year}{unit_initial}{count:06d}"
    
    def to_dict(self):
        user = User.query.get(self.user_id)
        sport = Sport.query.get(self.sport_id)
        return {
            'id': self.id,
            'user_id': self.user_id,
            'athlete_name': user.name if user else None,
            'athlete_unit': user.unit if user else None,
            'sport_id': self.sport_id,
            'sport_name': sport.name if sport else None,
            'sport_category': sport.category if sport else None,
            'status': self.status,
            'registration_number': self.registration_number,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else None
        }
