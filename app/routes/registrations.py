from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Registration, Sport, User

registrations = Blueprint('registrations', __name__)

@registrations.route('', methods=['GET'])
@login_required
def get_registrations():
    registrations_list = Registration.query.filter_by(user_id=current_user.id).all()
    return jsonify({
        'registrations': [reg.to_dict() for reg in registrations_list]
    })

@registrations.route('', methods=['POST'])
@login_required
def create_registration():
    data = request.get_json()
    
    if not data or not data.get('sport_id'):
        return jsonify({'error': '请选择项目'}), 400
    
    sport = Sport.query.get(data['sport_id'])
    if not sport:
        return jsonify({'error': '项目不存在'}), 404
    
    existing = Registration.query.filter_by(
        user_id=current_user.id,
        sport_id=sport.id
    ).filter(Registration.status.in_(['pending', 'confirmed'])).first()
    
    if existing:
        return jsonify({'error': '您已报名该项目'}), 400
    
    if sport.is_full():
        return jsonify({'error': '该项目名额已满'}), 400
    
    registration = Registration(
        user_id=current_user.id,
        sport_id=sport.id,
        status='pending'
    )
    
    db.session.add(registration)
    db.session.commit()
    
    return jsonify({
        'message': '报名成功，等待教练审核',
        'registration': registration.to_dict()
    }), 201

@registrations.route('/<int:reg_id>', methods=['PUT'])
@login_required
def update_registration(reg_id):
    registration = Registration.query.get_or_404(reg_id)
    
    if registration.user_id != current_user.id:
        return jsonify({'error': '权限不足'}), 403
    
    if registration.status == 'cancelled':
        return jsonify({'error': '该报名已取消'}), 400
    
    data = request.get_json()
    
    if data.get('new_sport_id'):
        new_sport = Sport.query.get(data['new_sport_id'])
        if not new_sport:
            return jsonify({'error': '新项目不存在'}), 404
        
        if new_sport.is_full():
            return jsonify({'error': '新项目名额已满'}), 400
        
        existing = Registration.query.filter_by(
            user_id=current_user.id,
            sport_id=new_sport.id
        ).filter(Registration.status.in_(['pending', 'confirmed'])).first()
        
        if existing:
            return jsonify({'error': '您已报名该新项目'}), 400
        
        registration.sport_id = new_sport.id
        registration.status = 'pending'
    
    db.session.commit()
    
    return jsonify({
        'message': '报名信息已更新',
        'registration': registration.to_dict()
    })

@registrations.route('/<int:reg_id>/cancel', methods=['POST'])
@login_required
def cancel_registration(reg_id):
    registration = Registration.query.get_or_404(reg_id)
    
    if registration.user_id != current_user.id:
        return jsonify({'error': '权限不足'}), 403
    
    if registration.status == 'cancelled':
        return jsonify({'error': '该报名已取消'}), 400
    
    registration.status = 'cancelled'
    db.session.commit()
    
    return jsonify({
        'message': '报名已取消',
        'registration': registration.to_dict()
    })
