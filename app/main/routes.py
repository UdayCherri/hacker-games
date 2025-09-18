from flask import render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from app import db, redis_client
from app.main import bp
from app.models import User, Challenge, Category, Submission
from app.auth.forms import FlagSubmissionForm
from datetime import datetime
import json

@bp.route('/')
@bp.route('/index')
def index():
    """Homepage with welcome message and recent announcements"""
    announcements = []  # We'll implement announcements later
    return render_template('index.html', title='Home', announcements=announcements)

@bp.route('/health')
def health_check():
    """Health check endpoint for deployment platforms."""
    return jsonify({
        'status': 'healthy',
        'platform': 'HackerTroupe CTF',
        'version': '1.0.0'
    }), 200

@bp.route('/challenges')
@login_required
def challenges():
    """Display all challenges grouped by category"""
    categories = Category.query.all()
    challenges_by_category = {}
    
    for category in categories:
        category_challenges = Challenge.query.filter_by(
            category_id=category.id, 
            is_active=True
        ).all()
        
        # Add solve status for current user
        for challenge in category_challenges:
            challenge.solved_by_user = current_user.has_solved(challenge.id)
            challenge.calculate_dynamic_points()
        
        challenges_by_category[category] = category_challenges
    
    return render_template('challenges.html', 
                         title='Challenges', 
                         challenges_by_category=challenges_by_category)

@bp.route('/challenge/<int:id>')
@login_required
def challenge_detail(id):
    """Display individual challenge with submission form"""
    challenge = Challenge.query.get_or_404(id)
    if not challenge.is_active:
        flash('Challenge is not active', 'warning')
        return redirect(url_for('main.challenges'))
    
    form = FlagSubmissionForm()
    solved = current_user.has_solved(id)
    
    # Get user's previous submissions for this challenge
    user_submissions = Submission.query.filter_by(
        user_id=current_user.id,
        challenge_id=id
    ).order_by(Submission.submitted_at.desc()).limit(5).all()
    
    return render_template('challenge_detail.html',
                         title=challenge.name,
                         challenge=challenge,
                         form=form,
                         solved=solved,
                         submissions=user_submissions)

@bp.route('/submit_flag/<int:challenge_id>', methods=['POST'])
@login_required
def submit_flag(challenge_id):
    """Handle flag submission"""
    challenge = Challenge.query.get_or_404(challenge_id)
    form = FlagSubmissionForm()
    
    if not challenge.is_active:
        flash('Challenge is not active', 'warning')
        return redirect(url_for('main.challenges'))
    
    if form.validate_on_submit():
        # Check if user already solved this challenge
        if current_user.has_solved(challenge_id):
            flash('You have already solved this challenge!', 'info')
            return redirect(url_for('main.challenge_detail', id=challenge_id))
        
        submitted_flag = form.flag.data.strip()
        is_correct = challenge.validate_flag(submitted_flag)
        
        # Create submission record
        submission = Submission(
            user_id=current_user.id,
            challenge_id=challenge_id,
            submitted_flag=submitted_flag,
            is_correct=is_correct,
            ip_address=request.remote_addr
        )
        
        if is_correct:
            # Award points (current dynamic points)
            submission.points_awarded = challenge.current_points
            
            # Update challenge solve count and recalculate points
            challenge.solve_count += 1
            challenge.calculate_dynamic_points()
            
            # Update user's last submission time for tiebreaker
            current_user.last_submission = datetime.utcnow()
            
            flash(f'Correct! You earned {submission.points_awarded} points!', 'success')
        else:
            # Wrong submission penalty
            submission.points_awarded = -current_app.config['WRONG_FLAG_PENALTY']
            flash(f'Incorrect flag. -{current_app.config["WRONG_FLAG_PENALTY"]} points penalty.', 'danger')
        
        db.session.add(submission)
        db.session.commit()
        
        # Recalculate user score
        current_user.calculate_score()
        db.session.commit()
        
        # Clear leaderboard cache
        if redis_client:
            redis_client.delete('leaderboard')
    
    return redirect(url_for('main.challenge_detail', id=challenge_id))

@bp.route('/leaderboard')
def leaderboard():
    """Display user rankings"""
    # Try to get from cache first
    cached_leaderboard = None
    if redis_client:
        try:
            cached_data = redis_client.get('leaderboard')
            if cached_data:
                cached_leaderboard = json.loads(cached_data)
        except:
            pass
    
    if cached_leaderboard:
        users = cached_leaderboard
    else:
        # Calculate fresh leaderboard
        users = User.query.filter(User.score > 0).order_by(
            User.score.desc(), 
            User.last_submission.asc()
        ).all()
        
        # Recalculate scores for all users
        for user in users:
            user.calculate_score()
        
        db.session.commit()
        
        # Refresh query after score updates
        users = User.query.filter(User.score > 0).order_by(
            User.score.desc(), 
            User.last_submission.asc()
        ).all()
        
        # Cache for 5 minutes
        if redis_client:
            try:
                leaderboard_data = [
                    {
                        'username': user.username,
                        'score': user.score,
                        'solved_count': len(user.get_solved_challenges())
                    } for user in users
                ]
                redis_client.setex('leaderboard', 300, json.dumps(leaderboard_data))
            except:
                pass
    
    return render_template('leaderboard.html', title='Leaderboard', users=users)

@bp.route('/profile')
@login_required
def profile():
    """User profile page showing solved challenges and stats"""
    solved_challenges = []
    for challenge_id in current_user.get_solved_challenges():
        challenge = Challenge.query.get(challenge_id)
        if challenge:
            solved_challenges.append(challenge)
    
    stats = {
        'total_submissions': current_user.submissions.count(),
        'correct_submissions': current_user.submissions.filter_by(is_correct=True).count(),
        'solved_challenges': len(solved_challenges),
        'current_score': current_user.score
    }
    
    return render_template('profile.html', 
                         title='Profile', 
                         solved_challenges=solved_challenges,
                         stats=stats)