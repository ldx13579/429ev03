from flask import Blueprint, request, jsonify
from flask_login import login_required
from app import db
from app.models import TeamStanding, Result, User, Sport

standings = Blueprint('standings', __name__)

@standings.route('/team', methods=['GET'])
@login_required
def get_team_standings():
    TeamStanding.recalculate_all()
    
    standings = TeamStanding.query.order_by(TeamStanding.rank).all()
    
    return jsonify({
        'standings': [s.to_dict() for s in standings]
    })

@standings.route('/medal-count', methods=['GET'])
@login_required
def get_medal_count():
    TeamStanding.recalculate_all()
    
    standings = TeamStanding.query.order_by(
        TeamStanding.gold_count.desc(),
        TeamStanding.silver_count.desc(),
        TeamStanding.bronze_count.desc()
    ).all()
    
    medal_data = []
    for i, standing in enumerate(standings, 1):
        medal_data.append({
            'rank': i,
            'unit': standing.unit,
            'gold': standing.gold_count,
            'silver': standing.silver_count,
            'bronze': standing.bronze_count,
            'total': standing.total_medals
        })
    
    return jsonify({
        'medal_counts': medal_data
    })

@standings.route('/athlete-points', methods=['GET'])
@login_required
def get_athlete_points():
    from sqlalchemy import func
    
    results = Result.query.filter(
        Result.status == 'confirmed',
        Result.total_points > 0
    ).all()
    
    athlete_stats = {}
    for result in results:
        user_id = result.user_id
        if user_id not in athlete_stats:
            user = User.query.get(user_id)
            if not user:
                continue
            athlete_stats[user_id] = {
                'user_id': user_id,
                'name': user.name,
                'unit': user.unit,
                'total_points': 0,
                'gold_count': 0,
                'silver_count': 0,
                'bronze_count': 0
            }
        
        athlete_stats[user_id]['total_points'] += result.total_points
        if result.medal_type == 'gold':
            athlete_stats[user_id]['gold_count'] += 1
        elif result.medal_type == 'silver':
            athlete_stats[user_id]['silver_count'] += 1
        elif result.medal_type == 'bronze':
            athlete_stats[user_id]['bronze_count'] += 1
    
    athlete_list = list(athlete_stats.values())
    athlete_list.sort(key=lambda x: (-x['total_points'], -x['gold_count'], -x['silver_count'], -x['bronze_count']))
    
    for i, athlete in enumerate(athlete_list, 1):
        athlete['rank'] = i
    
    return jsonify({
        'athletes': athlete_list
    })

@standings.route('/sports-summary', methods=['GET'])
@login_required
def get_sports_summary():
    from sqlalchemy import func
    
    sport_ids = db.session.query(Result.sport_id).filter(
        Result.status == 'confirmed'
    ).distinct().all()
    sport_ids = [sid[0] for sid in sport_ids]
    
    sports_summary = []
    for sport_id in sport_ids:
        sport = Sport.query.get(sport_id)
        if not sport:
            continue
        
        results = Result.query.filter_by(
            sport_id=sport_id,
            status='confirmed'
        ).order_by(Result.rank).all()
        
        medalists = []
        for result in results[:3]:
            user = User.query.get(result.user_id)
            medalists.append({
                'rank': result.rank,
                'name': user.name if user else None,
                'unit': user.unit if user else None,
                'score': result.score,
                'medal_type': result.medal_type
            })
        
        sports_summary.append({
            'sport_id': sport.id,
            'sport_name': sport.name,
            'category': sport.category,
            'total_participants': len(results),
            'medalists': medalists
        })
    
    return jsonify({
        'sports_summary': sports_summary
    })

@standings.route('/recalculate', methods=['POST'])
@login_required
def recalculate_standings():
    from app.models import TeamStanding
    
    standings = TeamStanding.recalculate_all()
    
    return jsonify({
        'message': '排名已重新计算',
        'total_teams': len(standings)
    })
