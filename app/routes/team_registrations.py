from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import TeamRegistration, Registration, Sport, User

team_registrations = Blueprint('team_registrations', __name__)

def coach_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': '请先登录'}), 401
        if current_user.role != 'coach':
            return jsonify({'error': '权限不足，需要教练/领队权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

@team_registrations.route('/relay-sports', methods=['GET'])
@login_required
def get_relay_sports():
    sports = Sport.query.filter_by(is_relay=True).all()
    return jsonify({
        'sports': [sport.to_dict() for sport in sports]
    })

@team_registrations.route('', methods=['GET'])
@login_required
@coach_required
def get_team_registrations():
    sport_id = request.args.get('sport_id', type=int)
    status = request.args.get('status')
    
    query = TeamRegistration.query
    
    if sport_id:
        query = query.filter_by(sport_id=sport_id)
    if status:
        query = query.filter_by(status=status)
    
    team_regs = query.all()
    return jsonify({
        'team_registrations': [tr.to_dict() for tr in team_regs]
    })

@team_registrations.route('', methods=['POST'])
@login_required
@coach_required
def create_team_registration():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供报名数据'}), 400
    
    sport_id = data.get('sport_id')
    if not sport_id:
        return jsonify({'error': '请选择项目'}), 400
    
    athlete_ids = data.get('athlete_ids', [])
    if not athlete_ids or len(athlete_ids) < 1:
        return jsonify({'error': '请至少选择一名运动员'}), 400
    
    team_name = data.get('team_name', '')
    
    sport = Sport.query.get(sport_id)
    if not sport:
        return jsonify({'error': '项目不存在'}), 404
    
    if not sport.is_relay:
        return jsonify({'error': '该项目不支持组合报名'}), 400
    
    athletes = User.query.filter(User.id.in_(athlete_ids)).all()
    if len(athletes) != len(athlete_ids):
        return jsonify({'error': '部分运动员不存在'}), 404
    
    units = list(set([a.unit for a in athletes]))
    if len(units) > sport.max_units:
        return jsonify({'error': f'该项目最多允许 {sport.max_units} 个单位组合报名'}), 400
    
    for athlete in athletes:
        existing = Registration.query.filter_by(
            user_id=athlete.id,
            sport_id=sport_id
        ).filter(Registration.status.in_(['pending', 'confirmed'])).first()
        
        if existing:
            return jsonify({'error': f'运动员 {athlete.name} 已报名该项目'}), 400
    
    if sport.is_full():
        return jsonify({'error': '该项目名额已满'}), 400
    
    combined_unit_name = ' & '.join(units)
    
    team_reg = TeamRegistration(
        sport_id=sport_id,
        team_name=team_name or combined_unit_name,
        combined_unit_name=combined_unit_name,
        status='pending'
    )
    db.session.add(team_reg)
    db.session.flush()
    
    unit_count = len(units)
    share = 1.0 / unit_count if unit_count > 0 else 1.0
    
    for athlete in athletes:
        reg = Registration(
            user_id=athlete.id,
            sport_id=sport_id,
            team_registration_id=team_reg.id,
            status='pending',
            unit_share=share
        )
        db.session.add(reg)
    
    db.session.commit()
    
    return jsonify({
        'message': '组合报名创建成功',
        'team_registration': team_reg.to_dict()
    }), 201

@team_registrations.route('/<int:team_reg_id>', methods=['GET'])
@login_required
def get_team_registration(team_reg_id):
    team_reg = TeamRegistration.query.get_or_404(team_reg_id)
    
    if current_user.role != 'coach':
        regs = team_reg.registrations.filter_by(user_id=current_user.id).first()
        if not regs:
            return jsonify({'error': '权限不足'}), 403
    
    return jsonify(team_reg.to_dict())

@team_registrations.route('/<int:team_reg_id>/approve', methods=['POST'])
@login_required
@coach_required
def approve_team_registration(team_reg_id):
    team_reg = TeamRegistration.query.get_or_404(team_reg_id)
    
    if team_reg.status != 'pending':
        return jsonify({'error': '该报名状态不允许审核'}), 400
    
    sport = Sport.query.get(team_reg.sport_id)
    if sport.is_full():
        return jsonify({'error': '该项目名额已满'}), 400
    
    team_reg.status = 'confirmed'
    team_reg.generate_relay_number()
    
    regs = team_reg.registrations.all()
    for reg in regs:
        reg.status = 'confirmed'
        reg.generate_registration_number()
        reg.generate_checkin_token()
    
    db.session.commit()
    
    return jsonify({
        'message': '组合报名审核通过',
        'team_registration': team_reg.to_dict()
    })

@team_registrations.route('/<int:team_reg_id>/reject', methods=['POST'])
@login_required
@coach_required
def reject_team_registration(team_reg_id):
    team_reg = TeamRegistration.query.get_or_404(team_reg_id)
    
    if team_reg.status != 'pending':
        return jsonify({'error': '该报名状态不允许审核'}), 400
    
    team_reg.status = 'rejected'
    
    regs = team_reg.registrations.all()
    for reg in regs:
        reg.status = 'rejected'
    
    db.session.commit()
    
    return jsonify({
        'message': '组合报名已拒绝',
        'team_registration': team_reg.to_dict()
    })

@team_registrations.route('/<int:team_reg_id>/add-athlete', methods=['POST'])
@login_required
@coach_required
def add_athlete_to_team(team_reg_id):
    team_reg = TeamRegistration.query.get_or_404(team_reg_id)
    
    if team_reg.status != 'pending':
        return jsonify({'error': '只能在待审核状态添加运动员'}), 400
    
    data = request.get_json()
    athlete_id = data.get('athlete_id')
    
    if not athlete_id:
        return jsonify({'error': '请选择运动员'}), 400
    
    athlete = User.query.get(athlete_id)
    if not athlete:
        return jsonify({'error': '运动员不存在'}), 404
    
    sport = Sport.query.get(team_reg.sport_id)
    existing_units = team_reg.get_units()
    
    if athlete.unit not in existing_units and len(existing_units) >= sport.max_units:
        return jsonify({'error': f'已达到最大单位数限制 ({sport.max_units})'}), 400
    
    existing = Registration.query.filter_by(
        user_id=athlete_id,
        sport_id=team_reg.sport_id
    ).filter(Registration.status.in_(['pending', 'confirmed'])).first()
    
    if existing:
        return jsonify({'error': '该运动员已报名该项目'}), 400
    
    units = list(set(existing_units + [athlete.unit]))
    unit_count = len(units)
    share = 1.0 / unit_count if unit_count > 0 else 1.0
    
    reg = Registration(
        user_id=athlete_id,
        sport_id=team_reg.sport_id,
        team_registration_id=team_reg.id,
        status='pending',
        unit_share=share
    )
    db.session.add(reg)
    
    team_reg.combined_unit_name = ' & '.join(units)
    all_regs = team_reg.registrations.all()
    for r in all_regs:
        r.unit_share = share
    
    db.session.commit()
    
    return jsonify({
        'message': '运动员已添加',
        'team_registration': team_reg.to_dict()
    })

@team_registrations.route('/<int:team_reg_id>/remove-athlete/<int:reg_id>', methods=['POST'])
@login_required
@coach_required
def remove_athlete_from_team(team_reg_id, reg_id):
    team_reg = TeamRegistration.query.get_or_404(team_reg_id)
    
    if team_reg.status != 'pending':
        return jsonify({'error': '只能在待审核状态移除运动员'}), 400
    
    reg = Registration.query.get(reg_id)
    if not reg or reg.team_registration_id != team_reg.id:
        return jsonify({'error': '该运动员不在此组合中'}), 404
    
    db.session.delete(reg)
    
    remaining_regs = team_reg.registrations.filter(Registration.id != reg_id).all()
    if remaining_regs:
        units = list(set([User.query.get(r.user_id).unit for r in remaining_regs if r.user_id]))
        unit_count = len(units)
        share = 1.0 / unit_count if unit_count > 0 else 1.0
        
        team_reg.combined_unit_name = ' & '.join(units)
        for r in remaining_regs:
            r.unit_share = share
    else:
        db.session.delete(team_reg)
    
    db.session.commit()
    
    return jsonify({
        'message': '运动员已移除',
        'team_registration': team_reg.to_dict() if TeamRegistration.query.get(team_reg_id) else None
    })
