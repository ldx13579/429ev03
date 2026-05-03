from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Registration, Sport, User, Message

checkin = Blueprint('checkin', __name__)

def coach_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': '请先登录'}), 401
        if current_user.role != 'coach':
            return jsonify({'error': '权限不足，需要裁判权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

@checkin.route('/sports/<int:sport_id>/registrations', methods=['GET'])
@login_required
@coach_required
def get_checkin_registrations(sport_id):
    registrations = Registration.query.filter_by(
        sport_id=sport_id,
        status='confirmed'
    ).all()
    
    return jsonify({
        'registrations': [reg.to_dict() for reg in registrations]
    })

@checkin.route('/scan/<token>', methods=['POST'])
@login_required
@coach_required
def scan_checkin(token):
    registration = Registration.query.filter_by(checkin_token=token).first()
    
    if not registration:
        return jsonify({'error': '无效的检录令牌'}), 404
    
    if registration.status != 'confirmed':
        return jsonify({'error': '该报名状态不允许检录'}), 400
    
    if registration.is_checked_in:
        return jsonify({
            'message': '该运动员已检录',
            'registration': registration.to_dict()
        })
    
    sport = Sport.query.get(registration.sport_id)
    checkin_time = datetime.utcnow()
    if sport and sport.event_time:
        if checkin_time > sport.event_time:
            return jsonify({
                'error': '比赛已开始，无法检录。检录时间已截止。'
            }), 400
    
    registration.is_checked_in = True
    registration.checked_in_at = checkin_time
    db.session.commit()
    
    user = User.query.get(registration.user_id)
    sport = Sport.query.get(registration.sport_id)
    if user and sport:
        message_title = f'检录成功：{sport.name}'
        message_content = f'您在「{sport.name}」项目的检录已完成。\n检录时间：{datetime.utcnow().strftime("%Y-%m-%d %H:%M")}'
        
        Message.send_system_message(
            receiver_id=user.id,
            title=message_title,
            content=message_content,
            related_id=registration.id,
            related_type='checkin'
        )
    
    return jsonify({
        'message': '检录成功',
        'registration': registration.to_dict()
    })

@checkin.route('/manual/<int:registration_id>', methods=['POST'])
@login_required
@coach_required
def manual_checkin(registration_id):
    registration = Registration.query.get_or_404(registration_id)
    
    if registration.status != 'confirmed':
        return jsonify({'error': '该报名状态不允许检录'}), 400
    
    if registration.is_checked_in:
        return jsonify({
            'message': '该运动员已检录',
            'registration': registration.to_dict()
        })
    
    sport = Sport.query.get(registration.sport_id)
    checkin_time = datetime.utcnow()
    if sport and sport.event_time:
        if checkin_time > sport.event_time:
            return jsonify({
                'error': '比赛已开始，无法检录。检录时间已截止。'
            }), 400
    
    registration.is_checked_in = True
    registration.checked_in_at = checkin_time
    db.session.commit()
    
    user = User.query.get(registration.user_id)
    sport = Sport.query.get(registration.sport_id)
    if user and sport:
        message_title = f'检录成功：{sport.name}'
        message_content = f'您在「{sport.name}」项目的检录已完成。\n检录时间：{datetime.utcnow().strftime("%Y-%m-%d %H:%M")}'
        
        Message.send_system_message(
            receiver_id=user.id,
            title=message_title,
            content=message_content,
            related_id=registration.id,
            related_type='checkin'
        )
    
    return jsonify({
        'message': '检录成功',
        'registration': registration.to_dict()
    })

@checkin.route('/cancel/<int:registration_id>', methods=['POST'])
@login_required
@coach_required
def cancel_checkin(registration_id):
    registration = Registration.query.get_or_404(registration_id)
    
    if not registration.is_checked_in:
        return jsonify({'error': '该运动员尚未检录'}), 400
    
    registration.is_checked_in = False
    registration.checked_in_at = None
    db.session.commit()
    
    return jsonify({
        'message': '已取消检录',
        'registration': registration.to_dict()
    })

@checkin.route('/my-status/<int:sport_id>', methods=['GET'])
@login_required
def get_my_checkin_status(sport_id):
    registration = Registration.query.filter_by(
        user_id=current_user.id,
        sport_id=sport_id,
        status='confirmed'
    ).first()
    
    if not registration:
        return jsonify({'error': '未找到该项目的报名记录'}), 404
    
    return jsonify({
        'is_checked_in': registration.is_checked_in,
        'checked_in_at': registration.checked_in_at.strftime('%Y-%m-%d %H:%M') if registration.checked_in_at else None,
        'checkin_token': registration.checkin_token,
        'registration': registration.to_dict()
    })
