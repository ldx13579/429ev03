from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models import Announcement, Message, User

announcements = Blueprint('announcements', __name__)

def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': '请先登录'}), 401
        if current_user.role != 'coach':
            return jsonify({'error': '权限不足，需要管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

@announcements.route('', methods=['GET'])
@login_required
def get_announcements():
    announcements = Announcement.get_visible_for_user(current_user)
    return jsonify({
        'announcements': [a.to_dict() for a in announcements]
    })

@announcements.route('/<int:announcement_id>', methods=['GET'])
@login_required
def get_announcement_detail(announcement_id):
    announcement = Announcement.query.get_or_404(announcement_id)
    return jsonify(announcement.to_dict())

@announcements.route('', methods=['POST'])
@login_required
@admin_required
def create_announcement():
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('content'):
        return jsonify({'error': '请提供标题和内容'}), 400
    
    publish_time = None
    if data.get('publish_time'):
        try:
            publish_time = datetime.strptime(data['publish_time'], '%Y-%m-%d %H:%M')
        except:
            publish_time = datetime.utcnow()
    
    expire_time = None
    if data.get('expire_time'):
        try:
            expire_time = datetime.strptime(data['expire_time'], '%Y-%m-%d %H:%M')
        except:
            expire_time = None
    
    announcement = Announcement(
        title=data['title'],
        content=data['content'],
        type=data.get('type', 'notice'),
        priority=data.get('priority', 0),
        is_pinned=data.get('is_pinned', False),
        target_type=data.get('target_type', 'all'),
        target_value=data.get('target_value'),
        publisher_id=current_user.id,
        publish_time=publish_time or datetime.utcnow(),
        expire_time=expire_time
    )
    
    db.session.add(announcement)
    db.session.commit()
    
    if data.get('send_message', False):
        receivers = []
        if announcement.target_type == 'all':
            receivers = User.query.all()
        elif announcement.target_type == 'unit' and announcement.target_value:
            receivers = User.query.filter_by(unit=announcement.target_value).all()
        elif announcement.target_type == 'athlete':
            receivers = User.query.filter_by(role='athlete').all()
        elif announcement.target_type == 'coach':
            receivers = User.query.filter_by(role='coach').all()
        
        for receiver in receivers:
            try:
                Message.send_system_message(
                    receiver_id=receiver.id,
                    title=f'新公告：{announcement.title}',
                    content=announcement.content,
                    related_id=announcement.id,
                    related_type='announcement'
                )
            except:
                continue
    
    return jsonify({
        'message': '公告创建成功',
        'announcement': announcement.to_dict()
    }), 201

@announcements.route('/<int:announcement_id>', methods=['PUT'])
@login_required
@admin_required
def update_announcement(announcement_id):
    announcement = Announcement.query.get_or_404(announcement_id)
    data = request.get_json()
    
    if data.get('title'):
        announcement.title = data['title']
    if data.get('content'):
        announcement.content = data['content']
    if data.get('type'):
        announcement.type = data['type']
    if 'priority' in data:
        announcement.priority = data['priority']
    if 'is_pinned' in data:
        announcement.is_pinned = data['is_pinned']
    if data.get('status'):
        announcement.status = data['status']
    if data.get('expire_time'):
        try:
            announcement.expire_time = datetime.strptime(data['expire_time'], '%Y-%m-%d %H:%M')
        except:
            pass
    
    db.session.commit()
    
    return jsonify({
        'message': '公告更新成功',
        'announcement': announcement.to_dict()
    })

@announcements.route('/<int:announcement_id>', methods=['DELETE'])
@login_required
@admin_required
def delete_announcement(announcement_id):
    announcement = Announcement.query.get_or_404(announcement_id)
    
    db.session.delete(announcement)
    db.session.commit()
    
    return jsonify({
        'message': '公告已删除'
    })

@announcements.route('/types', methods=['GET'])
@login_required
def get_announcement_types():
    return jsonify({
        'types': [
            {'value': 'notice', 'label': '系统通知'},
            {'value': 'schedule', 'label': '日程变更'},
            {'value': 'check_in', 'label': '检录提醒'},
            {'value': 'result', 'label': '比赛结果'},
            {'value': 'emergency', 'label': '紧急通知'}
        ]
    })

@announcements.route('/admin', methods=['GET'])
@login_required
@admin_required
def get_all_announcements_admin():
    announcements = Announcement.query.order_by(
        Announcement.is_pinned.desc(),
        Announcement.publish_time.desc()
    ).all()
    
    return jsonify({
        'announcements': [a.to_dict() for a in announcements]
    })
