from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Sport, Registration

sports = Blueprint('sports', __name__)

@sports.route('', methods=['GET'])
@login_required
def get_sports():
    category = request.args.get('category')
    
    query = Sport.query
    
    if category:
        query = query.filter_by(category=category)
    
    sports_list = query.all()
    
    return jsonify({
        'sports': [sport.to_dict() for sport in sports_list]
    })

@sports.route('/categories', methods=['GET'])
@login_required
def get_categories():
    categories = db.session.query(Sport.category).distinct().all()
    return jsonify({
        'categories': [cat[0] for cat in categories]
    })

@sports.route('/<int:sport_id>', methods=['GET'])
@login_required
def get_sport(sport_id):
    sport = Sport.query.get_or_404(sport_id)
    
    is_registered = Registration.query.filter_by(
        user_id=current_user.id,
        sport_id=sport_id
    ).filter(Registration.status.in_(['pending', 'confirmed'])).first() is not None
    
    sport_dict = sport.to_dict()
    sport_dict['is_registered'] = is_registered
    
    return jsonify(sport_dict)

@sports.route('', methods=['POST'])
@login_required
def create_sport():
    if current_user.role != 'coach':
        return jsonify({'error': '权限不足'}), 403
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': '请提供项目信息'}), 400
    
    from datetime import datetime
    try:
        event_time = datetime.strptime(data['event_time'], '%Y-%m-%d %H:%M')
    except:
        return jsonify({'error': '时间格式错误，请使用YYYY-MM-DD HH:MM'}), 400
    
    sport = Sport(
        name=data['name'],
        category=data['category'],
        max_participants=data['max_participants'],
        event_time=event_time,
        location=data.get('location'),
        description=data.get('description')
    )
    
    db.session.add(sport)
    db.session.commit()
    
    return jsonify({
        'message': '项目创建成功',
        'sport': sport.to_dict()
    }), 201
