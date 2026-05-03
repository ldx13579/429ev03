from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db
from sqlalchemy import and_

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
    category = db.Column(db.String(50), nullable=False)
    max_participants = db.Column(db.Integer, nullable=False)
    event_time = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(100))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    version = db.Column(db.Integer, default=0, nullable=False)
    is_relay = db.Column(db.Boolean, default=False)
    max_units = db.Column(db.Integer, default=1)
    checkin_required = db.Column(db.Boolean, default=True)
    
    registrations = db.relationship('Registration', backref='sport', lazy='dynamic')
    team_registrations = db.relationship('TeamRegistration', backref='sport', lazy='dynamic')
    
    def current_participants(self):
        return Registration.query.filter_by(
            sport_id=self.id,
            status='confirmed'
        ).count()
    
    def is_full(self):
        return self.current_participants() >= self.max_participants
    
    def is_unpopular(self):
        if self.max_participants == 0:
            return False
        return (self.current_participants() / self.max_participants) < 0.3
    
    def to_dict(self):
        current = self.current_participants()
        max_p = self.max_participants
        percentage = round((current / max_p) * 100, 1) if max_p > 0 else 0
        
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'max_participants': max_p,
            'current_participants': current,
            'is_full': self.is_full(),
            'is_unpopular': self.is_unpopular(),
            'percentage': percentage,
            'event_time': self.event_time.strftime('%Y-%m-%d %H:%M') if self.event_time else None,
            'location': self.location,
            'description': self.description,
            'is_relay': self.is_relay,
            'max_units': self.max_units,
            'checkin_required': self.checkin_required
        }

class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sport_id = db.Column(db.Integer, db.ForeignKey('sport.id'), nullable=False)
    team_registration_id = db.Column(db.Integer, db.ForeignKey('team_registration.id'))
    status = db.Column(db.String(20), default='pending')
    registration_number = db.Column(db.String(20), unique=True)
    is_checked_in = db.Column(db.Boolean, default=False)
    checked_in_at = db.Column(db.DateTime)
    checkin_token = db.Column(db.String(64), unique=True)
    unit_share = db.Column(db.Float, default=1.0)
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
    
    def generate_checkin_token(self):
        import secrets
        import hashlib
        if not self.checkin_token and self.status == 'confirmed':
            raw_token = secrets.token_urlsafe(32)
            self.checkin_token = hashlib.sha256(f"{self.id}{raw_token}{datetime.utcnow()}".encode()).hexdigest()[:32]
    
    def to_dict(self):
        user = User.query.get(self.user_id)
        sport = Sport.query.get(self.sport_id)
        team_reg = TeamRegistration.query.get(self.team_registration_id) if self.team_registration_id else None
        
        return {
            'id': self.id,
            'user_id': self.user_id,
            'athlete_name': user.name if user else None,
            'athlete_unit': user.unit if user else None,
            'sport_id': self.sport_id,
            'sport_name': sport.name if sport else None,
            'sport_category': sport.category if sport else None,
            'is_relay': sport.is_relay if sport else False,
            'team_registration_id': self.team_registration_id,
            'team_name': team_reg.team_name if team_reg else None,
            'status': self.status,
            'registration_number': self.registration_number,
            'is_checked_in': self.is_checked_in,
            'checked_in_at': self.checked_in_at.strftime('%Y-%m-%d %H:%M') if self.checked_in_at else None,
            'checkin_token': self.checkin_token,
            'unit_share': self.unit_share,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else None
        }

class TeamRegistration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sport_id = db.Column(db.Integer, db.ForeignKey('sport.id'), nullable=False)
    team_name = db.Column(db.String(100))
    combined_unit_name = db.Column(db.String(200))
    relay_number = db.Column(db.String(20), unique=True)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    registrations = db.relationship('Registration', backref='team_registration', lazy='dynamic')
    
    def generate_relay_number(self):
        if not self.relay_number and self.status == 'confirmed':
            year = datetime.utcnow().year
            sport = Sport.query.get(self.sport_id)
            category_initial = sport.category[0] if sport and sport.category else 'R'
            count = TeamRegistration.query.filter_by(status='confirmed').count() + 1
            self.relay_number = f"{year}{category_initial}{count:05d}"
    
    def get_units(self):
        regs = self.registrations.filter_by(status='confirmed').all()
        units = list(set([User.query.get(r.user_id).unit for r in regs if r.user_id]))
        return units
    
    def get_unit_shares(self):
        units = self.get_units()
        if not units:
            return {}
        
        share = 1.0 / len(units)
        return {unit: share for unit in units}
    
    def to_dict(self):
        sport = Sport.query.get(self.sport_id)
        units = self.get_units()
        unit_shares = self.get_unit_shares()
        
        return {
            'id': self.id,
            'sport_id': self.sport_id,
            'sport_name': sport.name if sport else None,
            'team_name': self.team_name,
            'combined_unit_name': self.combined_unit_name,
            'relay_number': self.relay_number,
            'units': units,
            'unit_shares': unit_shares,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else None
        }

class ScoringRule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rank = db.Column(db.Integer, nullable=False)
    points = db.Column(db.Integer, default=0)
    is_record_bonus = db.Column(db.Boolean, default=False)
    category = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('rank', 'category', 'is_record_bonus', name='_rank_category_uc'),)
    
    @staticmethod
    def get_points_by_rank(rank, category=None):
        rule = ScoringRule.query.filter(
            and_(
                ScoringRule.rank == rank,
                ScoringRule.is_record_bonus == False,
                ScoringRule.category == category if category else True
            )
        ).first()
        if rule:
            return rule.points
        default_rules = {1: 10, 2: 7, 3: 5, 4: 3, 5: 2, 6: 1}
        return default_rules.get(rank, 0)
    
    @staticmethod
    def get_record_bonus(category=None):
        rule = ScoringRule.query.filter(
            and_(
                ScoringRule.is_record_bonus == True,
                ScoringRule.category == category if category else True
            )
        ).first()
        return rule.points if rule else 5

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    registration_id = db.Column(db.Integer, db.ForeignKey('registration.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sport_id = db.Column(db.Integer, db.ForeignKey('sport.id'), nullable=False)
    score = db.Column(db.String(50))
    score_numeric = db.Column(db.Float)
    rank = db.Column(db.Integer)
    points = db.Column(db.Integer, default=0)
    is_record = db.Column(db.Boolean, default=False)
    record_bonus = db.Column(db.Integer, default=0)
    total_points = db.Column(db.Integer, default=0)
    medal_type = db.Column(db.String(10))
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    registration = db.relationship('Registration', backref='results', lazy='joined')
    athlete = db.relationship('User', backref='results', lazy='joined')
    sport = db.relationship('Sport', backref='results', lazy='joined')
    
    __table_args__ = (db.UniqueConstraint('registration_id', name='_registration_result_uc'),)
    
    def calculate_points(self):
        if self.rank:
            base_points = ScoringRule.get_points_by_rank(self.rank, self.sport.category if self.sport else None)
            self.points = base_points
            if self.is_record:
                self.record_bonus = ScoringRule.get_record_bonus(self.sport.category if self.sport else None)
            else:
                self.record_bonus = 0
            self.total_points = self.points + self.record_bonus
        
        if self.rank == 1:
            self.medal_type = 'gold'
        elif self.rank == 2:
            self.medal_type = 'silver'
        elif self.rank == 3:
            self.medal_type = 'bronze'
        else:
            self.medal_type = None
    
    def to_dict(self):
        user = User.query.get(self.user_id)
        sport = Sport.query.get(self.sport_id)
        reg = Registration.query.get(self.registration_id)
        return {
            'id': self.id,
            'registration_id': self.registration_id,
            'user_id': self.user_id,
            'athlete_name': user.name if user else None,
            'athlete_unit': user.unit if user else None,
            'registration_number': reg.registration_number if reg else None,
            'sport_id': self.sport_id,
            'sport_name': sport.name if sport else None,
            'sport_category': sport.category if sport else None,
            'score': self.score,
            'score_numeric': self.score_numeric,
            'rank': self.rank,
            'points': self.points,
            'is_record': self.is_record,
            'record_bonus': self.record_bonus,
            'total_points': self.total_points,
            'medal_type': self.medal_type,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else None
        }

class TeamStanding(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    unit = db.Column(db.String(100), unique=True, nullable=False)
    total_points = db.Column(db.Integer, default=0)
    gold_count = db.Column(db.Integer, default=0)
    silver_count = db.Column(db.Integer, default=0)
    bronze_count = db.Column(db.Integer, default=0)
    total_medals = db.Column(db.Integer, default=0)
    rank = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    @staticmethod
    def recalculate_all():
        from sqlalchemy import func
        
        results = Result.query.filter(
            Result.status == 'confirmed',
            Result.total_points > 0
        ).all()
        
        unit_stats = {}
        
        def add_unit_stats(unit, points, medal_type):
            if unit not in unit_stats:
                unit_stats[unit] = {
                    'total_points': 0,
                    'gold_count': 0,
                    'silver_count': 0,
                    'bronze_count': 0
                }
            unit_stats[unit]['total_points'] += points
            if medal_type == 'gold':
                unit_stats[unit]['gold_count'] += 1
            elif medal_type == 'silver':
                unit_stats[unit]['silver_count'] += 1
            elif medal_type == 'bronze':
                unit_stats[unit]['bronze_count'] += 1
        
        for result in results:
            reg = Registration.query.get(result.registration_id)
            if not reg:
                continue
            
            sport = Sport.query.get(result.sport_id)
            if sport and sport.checkin_required:
                if not reg.is_checked_in:
                    continue
                
                if sport.event_time and reg.checked_in_at:
                    if reg.checked_in_at > sport.event_time:
                        continue
            
            if reg.team_registration_id:
                team_reg = TeamRegistration.query.get(reg.team_registration_id)
                if team_reg:
                    unit_shares = team_reg.get_unit_shares()
                    if unit_shares:
                        share_count = len(unit_shares)
                        points_per_unit = int(result.total_points / share_count)
                        
                        for unit, share in unit_shares.items():
                            add_unit_stats(unit, points_per_unit, result.medal_type)
                    continue
            
            user = User.query.get(result.user_id)
            if not user:
                continue
            add_unit_stats(user.unit, result.total_points, result.medal_type)
        
        existing_standings = {s.unit: s for s in TeamStanding.query.all()}
        
        standings_list = []
        for unit, stats in unit_stats.items():
            if unit in existing_standings:
                standing = existing_standings[unit]
                standing.total_points = stats['total_points']
                standing.gold_count = stats['gold_count']
                standing.silver_count = stats['silver_count']
                standing.bronze_count = stats['bronze_count']
                standing.total_medals = stats['gold_count'] + stats['silver_count'] + stats['bronze_count']
            else:
                standing = TeamStanding(
                    unit=unit,
                    total_points=stats['total_points'],
                    gold_count=stats['gold_count'],
                    silver_count=stats['silver_count'],
                    bronze_count=stats['bronze_count'],
                    total_medals=stats['gold_count'] + stats['silver_count'] + stats['bronze_count']
                )
                db.session.add(standing)
            standings_list.append(standing)
        
        for unit in existing_standings:
            if unit not in unit_stats:
                standing = existing_standings[unit]
                standing.total_points = 0
                standing.gold_count = 0
                standing.silver_count = 0
                standing.bronze_count = 0
                standing.total_medals = 0
                standings_list.append(standing)
        
        standings_list.sort(key=lambda x: (-x.total_points, -x.gold_count, -x.silver_count, -x.bronze_count))
        for i, standing in enumerate(standings_list, 1):
            standing.rank = i
        
        db.session.commit()
        return standings_list
    
    def to_dict(self):
        return {
            'id': self.id,
            'unit': self.unit,
            'total_points': self.total_points,
            'gold_count': self.gold_count,
            'silver_count': self.silver_count,
            'bronze_count': self.bronze_count,
            'total_medals': self.total_medals,
            'rank': self.rank,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M') if self.updated_at else None
        }

class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), default='notice')
    priority = db.Column(db.Integer, default=0)
    is_pinned = db.Column(db.Boolean, default=False)
    target_type = db.Column(db.String(20), default='all')
    target_value = db.Column(db.String(100))
    publisher_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    status = db.Column(db.String(20), default='published')
    publish_time = db.Column(db.DateTime, default=datetime.utcnow)
    expire_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    publisher = db.relationship('User', backref='announcements', lazy='joined')
    
    @staticmethod
    def get_visible_for_user(user):
        now = datetime.utcnow()
        query = Announcement.query.filter(
            Announcement.status == 'published',
            Announcement.publish_time <= now,
            db.or_(Announcement.expire_time == None, Announcement.expire_time > now)
        ).order_by(Announcement.is_pinned.desc(), Announcement.priority.desc(), Announcement.publish_time.desc())
        
        return query.all()
    
    def to_dict(self):
        publisher = User.query.get(self.publisher_id)
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'type': self.type,
            'type_text': self.get_type_text(),
            'priority': self.priority,
            'is_pinned': self.is_pinned,
            'target_type': self.target_type,
            'target_value': self.target_value,
            'publisher_name': publisher.name if publisher else None,
            'publish_time': self.publish_time.strftime('%Y-%m-%d %H:%M') if self.publish_time else None,
            'expire_time': self.expire_time.strftime('%Y-%m-%d %H:%M') if self.expire_time else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None
        }
    
    def get_type_text(self):
        type_map = {
            'notice': '系统通知',
            'schedule': '日程变更',
            'check_in': '检录提醒',
            'result': '比赛结果',
            'emergency': '紧急通知'
        }
        return type_map.get(self.type, self.type)

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), default='system')
    related_id = db.Column(db.Integer)
    related_type = db.Column(db.String(50))
    is_read = db.Column(db.Boolean, default=False)
    read_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages', lazy='joined')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_messages', lazy='joined')
    
    @staticmethod
    def send_system_message(receiver_id, title, content, related_id=None, related_type=None):
        message = Message(
            receiver_id=receiver_id,
            title=title,
            content=content,
            type='system',
            related_id=related_id,
            related_type=related_type
        )
        db.session.add(message)
        db.session.commit()
        return message
    
    def mark_as_read(self):
        self.is_read = True
        self.read_time = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self):
        sender = User.query.get(self.sender_id)
        receiver = User.query.get(self.receiver_id)
        return {
            'id': self.id,
            'sender_id': self.sender_id,
            'sender_name': sender.name if sender else '系统',
            'receiver_id': self.receiver_id,
            'receiver_name': receiver.name if receiver else None,
            'title': self.title,
            'content': self.content,
            'type': self.type,
            'related_id': self.related_id,
            'related_type': self.related_type,
            'is_read': self.is_read,
            'read_time': self.read_time.strftime('%Y-%m-%d %H:%M') if self.read_time else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None
        }

class Declaration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(50), default='participation')
    content = db.Column(db.Text, nullable=False)
    is_signed = db.Column(db.Boolean, default=False)
    signed_time = db.Column(db.DateTime)
    signature_ip = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', backref='declarations', lazy='joined')
    
    __table_args__ = (db.UniqueConstraint('user_id', 'type', name='_user_type_uc'),)
    
    @staticmethod
    def get_or_create(user_id, type='participation'):
        declaration = Declaration.query.filter_by(user_id=user_id, type=type).first()
        if not declaration:
            default_content = """参赛声明

本人自愿参加本次运动会，已了解并同意遵守以下条款：

1. 本人确认身体健康，无任何不适宜参加剧烈运动的疾病。
2. 本人同意遵守运动会的所有规则和规定。
3. 本人了解比赛中可能存在的风险，并愿意自行承担相应责任。
4. 本人同意主办方拍摄、使用本人在比赛中的影像资料。
5. 本人确认所提供的个人信息真实有效。

签署即表示已阅读并同意以上条款。"""
            declaration = Declaration(
                user_id=user_id,
                type=type,
                content=default_content
            )
            db.session.add(declaration)
            db.session.commit()
        return declaration
    
    def sign(self, signature_ip=None):
        self.is_signed = True
        self.signed_time = datetime.utcnow()
        self.signature_ip = signature_ip
        db.session.commit()
    
    def to_dict(self):
        user = User.query.get(self.user_id)
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': user.name if user else None,
            'type': self.type,
            'content': self.content,
            'is_signed': self.is_signed,
            'signed_time': self.signed_time.strftime('%Y-%m-%d %H:%M') if self.signed_time else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None
        }
