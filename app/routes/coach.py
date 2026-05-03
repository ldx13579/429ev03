from flask import Blueprint, request, jsonify, make_response
from flask_login import login_required, current_user
from app import db
from app.models import Registration, User, Sport
from io import BytesIO
from openpyxl import Workbook
from datetime import datetime

coach = Blueprint('coach', __name__)

def coach_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': '请先登录'}), 401
        if current_user.role != 'coach':
            return jsonify({'error': '权限不足，需要教练/领队权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

@coach.route('/registrations', methods=['GET'])
@login_required
@coach_required
def get_unit_registrations():
    status = request.args.get('status')
    
    athletes = User.query.filter_by(
        unit=current_user.unit,
        role='athlete'
    ).all()
    
    athlete_ids = [a.id for a in athletes]
    
    query = Registration.query.filter(Registration.user_id.in_(athlete_ids))
    
    if status:
        query = query.filter_by(status=status)
    
    registrations_list = query.all()
    
    return jsonify({
        'registrations': [reg.to_dict() for reg in registrations_list]
    })

@coach.route('/registrations/<int:reg_id>/approve', methods=['POST'])
@login_required
@coach_required
def approve_registration(reg_id):
    registration = Registration.query.get_or_404(reg_id)
    
    athlete = User.query.get(registration.user_id)
    if athlete.unit != current_user.unit:
        return jsonify({'error': '权限不足，只能审核本单位运动员'}), 403
    
    if registration.status != 'pending':
        return jsonify({'error': '该报名状态不允许审核'}), 400
    
    sport = Sport.query.get(registration.sport_id)
    if sport.is_full():
        return jsonify({'error': '该项目名额已满'}), 400
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            current_version = sport.version
            
            if sport.is_full():
                return jsonify({'error': '该项目名额已满'}), 400
            
            registration.status = 'confirmed'
            registration.generate_registration_number()
            registration.generate_checkin_token()
            
            update_result = db.session.query(Sport).filter(
                Sport.id == sport.id,
                Sport.version == current_version
            ).update({
                'version': current_version + 1
            }, synchronize_session=False)
            
            if update_result == 0:
                db.session.rollback()
                if attempt < max_retries - 1:
                    db.session.refresh(sport)
                    continue
                else:
                    return jsonify({'error': '操作过于频繁，请稍后重试'}), 409
            
            db.session.commit()
            break
            
        except Exception as e:
            db.session.rollback()
            if attempt < max_retries - 1:
                db.session.refresh(sport)
                continue
            else:
                return jsonify({'error': '操作失败，请稍后重试'}), 500
    
    return jsonify({
        'message': '报名审核通过',
        'registration': registration.to_dict()
    })

@coach.route('/registrations/<int:reg_id>/reject', methods=['POST'])
@login_required
@coach_required
def reject_registration(reg_id):
    registration = Registration.query.get_or_404(reg_id)
    
    athlete = User.query.get(registration.user_id)
    if athlete.unit != current_user.unit:
        return jsonify({'error': '权限不足，只能审核本单位运动员'}), 403
    
    if registration.status != 'pending':
        return jsonify({'error': '该报名状态不允许审核'}), 400
    
    registration.status = 'rejected'
    db.session.commit()
    
    return jsonify({
        'message': '报名已拒绝',
        'registration': registration.to_dict()
    })

@coach.route('/registrations/<int:reg_id>/change_sport', methods=['POST'])
@login_required
@coach_required
def change_registration_sport(reg_id):
    registration = Registration.query.get_or_404(reg_id)
    
    athlete = User.query.get(registration.user_id)
    if athlete.unit != current_user.unit:
        return jsonify({'error': '权限不足，只能调整本单位运动员'}), 403
    
    data = request.get_json()
    if not data or not data.get('new_sport_id'):
        return jsonify({'error': '请提供新项目ID'}), 400
    
    new_sport = Sport.query.get(data['new_sport_id'])
    if not new_sport:
        return jsonify({'error': '新项目不存在'}), 404
    
    if new_sport.is_full():
        return jsonify({'error': '新项目名额已满'}), 400
    
    existing = Registration.query.filter_by(
        user_id=registration.user_id,
        sport_id=new_sport.id
    ).filter(Registration.status.in_(['pending', 'confirmed'])).first()
    
    if existing:
        return jsonify({'error': '该运动员已报名新项目'}), 400
    
    registration.sport_id = new_sport.id
    registration.status = 'pending'
    db.session.commit()
    
    return jsonify({
        'message': '报名项目已调整，需重新审核',
        'registration': registration.to_dict()
    })

@coach.route('/export', methods=['GET'])
@login_required
@coach_required
def export_registrations():
    athletes = User.query.filter_by(
        unit=current_user.unit,
        role='athlete'
    ).all()
    
    athlete_ids = [a.id for a in athletes]
    
    registrations_list = Registration.query.filter(
        Registration.user_id.in_(athlete_ids),
        Registration.status == 'confirmed'
    ).all()
    
    wb = Workbook()
    ws = wb.active
    ws.title = "报名汇总表"
    
    headers = ['序号', '运动员姓名', '单位', '项目名称', '项目类别', '报名状态', '参赛号', '报名时间', '最后更新']
    ws.append(headers)
    
    for idx, reg in enumerate(registrations_list, 1):
        user = User.query.get(reg.user_id)
        sport = Sport.query.get(reg.sport_id)
        
        status_text = {
            'pending': '待审核',
            'confirmed': '已通过',
            'rejected': '已拒绝',
            'cancelled': '已取消'
        }.get(reg.status, reg.status)
        
        ws.append([
            idx,
            user.name if user else '',
            user.unit if user else '',
            sport.name if sport else '',
            sport.category if sport else '',
            status_text,
            reg.registration_number or '',
            reg.created_at.strftime('%Y-%m-%d %H:%M') if reg.created_at else '',
            reg.updated_at.strftime('%Y-%m-%d %H:%M') if reg.updated_at else ''
        ])
    
    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2)
        ws.column_dimensions[column].width = adjusted_width
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    response.headers['Content-Disposition'] = f'attachment; filename=报名汇总表_{datetime.now().strftime("%Y%m%d%H%M%S")}.xlsx'
    
    return response

@coach.route('/athletes', methods=['GET'])
@login_required
@coach_required
def get_unit_athletes():
    athletes = User.query.filter_by(
        unit=current_user.unit,
        role='athlete'
    ).all()
    
    return jsonify({
        'athletes': [a.to_dict() for a in athletes]
    })
