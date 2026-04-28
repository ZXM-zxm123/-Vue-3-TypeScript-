from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import GameScore, User
from sqlalchemy import desc

game_bp = Blueprint('game', __name__)

@game_bp.route('/scores', methods=['POST'])
@jwt_required()
def submit_score():
    current_user_id = get_jwt_identity()
    
    data = request.get_json()
    
    if not data or 'score' not in data or 'steps_used' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    try:
        score = int(data['score'])
        steps_used = int(data['steps_used'])
        max_combo = int(data.get('max_combo', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid score data'}), 400
    
    if score < 0:
        return jsonify({'error': 'Score cannot be negative'}), 400
    
    if steps_used < 0:
        return jsonify({'error': 'Steps cannot be negative'}), 400
    
    try:
        game_score = GameScore(
            user_id=current_user_id,
            score=score,
            max_combo=max_combo,
            steps_used=steps_used,
            vocabulary_name=data.get('vocabulary_name')
        )
        db.session.add(game_score)
        db.session.commit()
        
        return jsonify({
            'message': 'Score submitted successfully',
            'score': game_score.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@game_bp.route('/scores/my', methods=['GET'])
@jwt_required()
def get_my_scores():
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = GameScore.query.filter_by(
        user_id=current_user_id
    ).order_by(desc(GameScore.created_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    scores = [score.to_dict() for score in pagination.items]
    
    return jsonify({
        'scores': scores,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages
    }), 200

@game_bp.route('/scores/my/best', methods=['GET'])
@jwt_required()
def get_my_best_scores():
    current_user_id = get_jwt_identity()
    
    best_scores = db.session.query(
        GameScore.vocabulary_name,
        db.func.max(GameScore.score).label('best_score'),
        db.func.max(GameScore.max_combo).label('best_combo'),
        db.func.count(GameScore.id).label('games_played')
    ).filter_by(
        user_id=current_user_id
    ).group_by(
        GameScore.vocabulary_name
    ).order_by(
        desc('best_score')
    ).all()
    
    result = []
    for row in best_scores:
        result.append({
            'vocabulary_name': row.vocabulary_name,
            'best_score': row.best_score,
            'best_combo': row.best_combo,
            'games_played': row.games_played
        })
    
    return jsonify({'best_scores': result}), 200

@game_bp.route('/leaderboard', methods=['GET'])
def get_leaderboard():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    vocabulary_name = request.args.get('vocabulary_name')
    
    query = db.session.query(
        User.username,
        GameScore.vocabulary_name,
        GameScore.score,
        GameScore.max_combo,
        GameScore.steps_used,
        GameScore.created_at
    ).join(
        User, GameScore.user_id == User.id
    )
    
    if vocabulary_name:
        query = query.filter(GameScore.vocabulary_name == vocabulary_name)
    
    subquery = db.session.query(
        GameScore.user_id,
        GameScore.vocabulary_name,
        db.func.max(GameScore.score).label('max_score')
    ).group_by(
        GameScore.user_id,
        GameScore.vocabulary_name
    ).subquery()
    
    final_query = query.join(
        subquery,
        db.and_(
            GameScore.user_id == subquery.c.user_id,
            GameScore.vocabulary_name == subquery.c.vocabulary_name,
            GameScore.score == subquery.c.max_score
        )
    ).order_by(
        desc(GameScore.score),
        GameScore.steps_used,
        desc(GameScore.created_at)
    )
    
    pagination = final_query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    leaderboard = []
    for i, row in enumerate(pagination.items):
        leaderboard.append({
            'rank': (pagination.page - 1) * pagination.per_page + i + 1,
            'username': row.username,
            'vocabulary_name': row.vocabulary_name,
            'score': row.score,
            'max_combo': row.max_combo,
            'steps_used': row.steps_used,
            'created_at': row.created_at.isoformat()
        })
    
    return jsonify({
        'leaderboard': leaderboard,
        'total': pagination.total,
        'page': pagination.page,
        'per_page': pagination.per_page,
        'pages': pagination.pages
    }), 200

@game_bp.route('/scores/<int:score_id>', methods=['GET'])
@jwt_required()
def get_score(score_id):
    current_user_id = get_jwt_identity()
    
    score = GameScore.query.get(score_id)
    
    if not score:
        return jsonify({'error': 'Score not found'}), 404
    
    if score.user_id != current_user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify({'score': score.to_dict()}), 200
