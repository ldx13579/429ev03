from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Result, Registration, User, Sport, TeamStanding, Message

results = Blueprint('results', __name__)

def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': '请先登录'}), 401
        if current_user.role != 'coach':
            return jsonify({'error': '权限不足，需要管理员/裁判权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

@results.route('/sports/<int:sport_id>/registrations', methods=['GET'])
@login_required
@admin_required
def get_sport_registrations(sport_id):
    registrations = Registration.query.filter_by(
        sport_id=sport_id,
        status='confirmed'
    ).all()
    
    results = [reg.to_dict() for reg in registrations]
    
    for r in results:
        existing_result = Result.query.filter_by(registration_id=r['id']).first()
        if existing_result:
            r['result'] = existing_result.to_dict()
        else:
            r['result'] = None
    
    return jsonify({
        'registrations': results
    })

@results.route('/enter', methods=['POST'])
@login_required
@admin_required
def enter_result():
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供成绩数据'}), 400
    
    registration_id = data.get('registration_id')
    if not registration_id:
        return jsonify({'error': '请选择运动员'}), 400
    
    registration = Registration.query.get(registration_id)
    if not registration:
        return jsonify({'error': '报名记录不存在'}), 404
    
    if registration.status != 'confirmed':
        return jsonify({'error': '只能录入已确认报名的成绩'}), 400
    
    existing_result = Result.query.filter_by(registration_id=registration_id).first()
    
    score = data.get('score', '')
    score_numeric = data.get('score_numeric')
    if score_numeric is not None:
        try:
            score_numeric = float(score_numeric)
        except:
            score_numeric = None
    
    if existing_result:
        existing_result.score = score
        existing_result.score_numeric = score_numeric
        existing_result.is_record = data.get('is_record', False)
        existing_result.status = 'pending'
    else:
        result = Result(
            registration_id=registration_id,
            user_id=registration.user_id,
            sport_id=registration.sport_id,
            score=score,
            score_numeric=score_numeric,
            is_record=data.get('is_record', False),
            status='pending'
        )
        db.session.add(result)
    
    db.session.commit()
    
    return jsonify({
        'message': '成绩录入成功'
    })

@results.route('/sports/<int:sport_id>/calculate-ranks', methods=['POST'])
@login_required
@admin_required
def calculate_ranks(sport_id):
    pending_results = Result.query.filter_by(
        sport_id=sport_id,
        status='pending'
    ).all()
    
    if not pending_results:
        return jsonify({'error': '没有待计算排名的成绩'}), 400
    
    results_with_score = [r for r in pending_results if r.score_numeric is not None]
    results_without_score = [r for r in pending_results if r.score_numeric is None]
    
    sport = Sport.query.get(sport_id)
    is_higher_better = sport.category in ['球类', '武术', '体操']
    
    results_with_score.sort(
        key=lambda x: x.score_numeric,
        reverse=is_higher_better
    )
    
    current_rank = 1
    for i, result in enumerate(results_with_score):
        if i > 0:
            prev_result = results_with_score[i - 1]
            if result.score_numeric != prev_result.score_numeric:
                current_rank = i + 1
        
        result.rank = current_rank
        result.calculate_points()
    
    max_rank = max([r.rank for r in results_with_score]) if results_with_score else 0
    for result in results_without_score:
        max_rank += 1
        result.rank = max_rank
        result.calculate_points()
    
    db.session.commit()
    
    return jsonify({
        'message': '排名计算完成',
        'total': len(pending_results)
    })

@results.route('/confirm/<int:result_id>', methods=['POST'])
@login_required
@admin_required
def confirm_result(result_id):
    result = Result.query.get_or_404(result_id)
    
    if result.status != 'pending':
        return jsonify({'error': '该成绩状态不允许确认'}), 400
    
    if result.rank is None:
        return jsonify({'error': '请先计算排名'}), 400
    
    result.status = 'confirmed'
    db.session.commit()
    
    TeamStanding.recalculate_all()
    
    user = User.query.get(result.user_id)
    sport = Sport.query.get(result.sport_id)
    if user and sport:
        medal_text = ''
        if result.medal_type == 'gold':
            medal_text = '，获得金牌！'
        elif result.medal_type == 'silver':
            medal_text = '，获得银牌！'
        elif result.medal_type == 'bronze':
            medal_text = '，获得铜牌！'
        
        message_title = f'比赛结果通知：{sport.name}'
        message_content = f'您在「{sport.name}」项目中的成绩已公布：\n成绩：{result.score}\n排名：第{result.rank}名\n获得积分：{result.total_points}分{medal_text}'
        
        Message.send_system_message(
            receiver_id=user.id,
            title=message_title,
            content=message_content,
            related_id=result.id,
            related_type='result'
        )
    
    return jsonify({
        'message': '成绩已确认',
        'result': result.to_dict()
    })

@results.route('/sports/<int:sport_id>', methods=['GET'])
@login_required
def get_sport_results(sport_id):
    results = Result.query.filter_by(
        sport_id=sport_id,
        status='confirmed'
    ).order_by(Result.rank).all()
    
    return jsonify({
        'results': [r.to_dict() for r in results]
    })

@results.route('/my-results', methods=['GET'])
@login_required
def get_my_results():
    results = Result.query.filter_by(
        user_id=current_user.id,
        status='confirmed'
    ).order_by(Result.created_at.desc()).all()
    
    return jsonify({
        'results': [r.to_dict() for r in results]
    })

@results.route('/<int:result_id>', methods=['GET'])
@login_required
def get_result_detail(result_id):
    result = Result.query.get_or_404(result_id)
    
    if current_user.role != 'coach' and result.user_id != current_user.id:
        return jsonify({'error': '权限不足'}), 403
    
    return jsonify(result.to_dict())
