from flask import jsonify, request
from flask_login import login_required, current_user
from app.api import bp
from app.models import User, Challenge, Category, Submission

@bp.route('/leaderboard')
def api_leaderboard():
    """API endpoint for leaderboard data"""
    users = User.query.filter(User.score > 0).order_by(
        User.score.desc(), 
        User.last_submission.asc()
    ).limit(50).all()
    
    leaderboard = []
    for rank, user in enumerate(users, 1):
        leaderboard.append({
            'rank': rank,
            'username': user.username,
            'score': user.score,
            'solved_count': len(user.get_solved_challenges()),
            'last_submission': user.last_submission.isoformat() if user.last_submission else None
        })
    
    return jsonify(leaderboard)

@bp.route('/challenges')
@login_required
def api_challenges():
    """API endpoint for challenges data"""
    challenges = Challenge.query.filter_by(is_active=True).all()
    
    challenges_data = []
    for challenge in challenges:
        challenge.calculate_dynamic_points()
        challenges_data.append({
            'id': challenge.id,
            'name': challenge.name,
            'description': challenge.description,
            'category': challenge.category.name,
            'points': challenge.current_points,
            'solved_by_user': current_user.has_solved(challenge.id),
            'solve_count': challenge.solve_count,
            'has_file': bool(challenge.file_path)
        })
    
    return jsonify(challenges_data)

@bp.route('/challenge/<int:id>')
@login_required
def api_challenge_detail(id):
    """API endpoint for individual challenge details"""
    challenge = Challenge.query.get_or_404(id)
    
    if not challenge.is_active:
        return jsonify({'error': 'Challenge not active'}), 404
    
    challenge_data = {
        'id': challenge.id,
        'name': challenge.name,
        'description': challenge.description,
        'category': challenge.category.name,
        'points': challenge.current_points,
        'solved_by_user': current_user.has_solved(challenge.id),
        'solve_count': challenge.solve_count,
        'has_file': bool(challenge.file_path),
        'hints': challenge.hints.split('\n') if challenge.hints else []
    }
    
    return jsonify(challenge_data)

@bp.route('/user/stats')
@login_required
def api_user_stats():
    """API endpoint for current user statistics"""
    solved_challenges = current_user.get_solved_challenges()
    
    stats = {
        'username': current_user.username,
        'score': current_user.score,
        'solved_count': len(solved_challenges),
        'total_submissions': current_user.submissions.count(),
        'correct_submissions': current_user.submissions.filter_by(is_correct=True).count(),
        'rank': get_user_rank(current_user.id)
    }
    
    return jsonify(stats)

def get_user_rank(user_id):
    """Get user's current rank"""
    users = User.query.filter(User.score > 0).order_by(
        User.score.desc(), 
        User.last_submission.asc()
    ).all()
    
    for rank, user in enumerate(users, 1):
        if user.id == user_id:
            return rank
    
    return None