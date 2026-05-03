from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Message, User

messages = Blueprint('messages', __name__)

@messages.route('', methods=['GET'])
@login_required
def get_my_messages():
    is_read = request.args.get('is_read')
    
    query = Message.query.filter_by(receiver_id=current_user.id)
    
    if is_read is not None:
        if is_read.lower() == 'true':
            query = query.filter_by(is_read=True)
        elif is_read.lower() == 'false':
            query = query.filter_by(is_read=False)
    
    messages_list = query.order_by(Message.created_at.desc()).all()
    
    return jsonify({
        'messages': [m.to_dict() for m in messages_list]
    })

@messages.route('/unread-count', methods=['GET'])
@login_required
def get_unread_count():
    count = Message.query.filter_by(
        receiver_id=current_user.id,
        is_read=False
    ).count()
    
    return jsonify({
        'unread_count': count
    })

@messages.route('/<int:message_id>', methods=['GET'])
@login_required
def get_message_detail(message_id):
    message = Message.query.get_or_404(message_id)
    
    if message.receiver_id != current_user.id:
        return jsonify({'error': '权限不足'}), 403
    
    if not message.is_read:
        message.mark_as_read()
    
    return jsonify(message.to_dict())

@messages.route('/mark-read/<int:message_id>', methods=['POST'])
@login_required
def mark_as_read(message_id):
    message = Message.query.get_or_404(message_id)
    
    if message.receiver_id != current_user.id:
        return jsonify({'error': '权限不足'}), 403
    
    message.mark_as_read()
    
    return jsonify({
        'message': '已标记为已读'
    })

@messages.route('/mark-all-read', methods=['POST'])
@login_required
def mark_all_as_read():
    Message.query.filter_by(
        receiver_id=current_user.id,
        is_read=False
    ).update({'is_read': True}, synchronize_session=False)
    
    db.session.commit()
    
    return jsonify({
        'message': '已全部标记为已读'
    })

@messages.route('/delete/<int:message_id>', methods=['POST'])
@login_required
def delete_message(message_id):
    message = Message.query.get_or_404(message_id)
    
    if message.receiver_id != current_user.id:
        return jsonify({'error': '权限不足'}), 403
    
    db.session.delete(message)
    db.session.commit()
    
    return jsonify({
        'message': '消息已删除'
    })

@messages.route('/send', methods=['POST'])
@login_required
def send_message():
    data = request.get_json()
    
    if not data or not data.get('receiver_id') or not data.get('title') or not data.get('content'):
        return jsonify({'error': '请提供完整的消息信息'}), 400
    
    receiver = User.query.get(data['receiver_id'])
    if not receiver:
        return jsonify({'error': '接收者不存在'}), 404
    
    message = Message(
        sender_id=current_user.id,
        receiver_id=data['receiver_id'],
        title=data['title'],
        content=data['content'],
        type='private'
    )
    
    db.session.add(message)
    db.session.commit()
    
    return jsonify({
        'message': '消息发送成功',
        'message_data': message.to_dict()
    }), 201
