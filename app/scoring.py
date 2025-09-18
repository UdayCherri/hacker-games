from app.models import User, Challenge, Submission
from app import db
import json

class ScoringSystem:
    """Handle dynamic scoring calculations"""
    
    @staticmethod
    def calculate_challenge_points(challenge):
        """Calculate current points for a challenge based on solve count"""
        from config import Config
        
        # Dynamic scoring formula: max(50, base_points - (solves * 5))
        points = max(
            Config.MIN_CHALLENGE_POINTS,
            challenge.base_points - (challenge.solve_count * Config.POINTS_DECAY_RATE)
        )
        
        challenge.current_points = points
        return points
    
    @staticmethod
    def recalculate_all_scores():
        """Recalculate scores for all users and challenges"""
        # First, recalculate challenge points
        challenges = Challenge.query.all()
        for challenge in challenges:
            ScoringSystem.calculate_challenge_points(challenge)
        
        # Then recalculate user scores
        users = User.query.all()
        for user in users:
            user.calculate_score()
        
        db.session.commit()
    
    @staticmethod
    def get_leaderboard_with_tiebreaker():
        """Get leaderboard with proper tiebreaker handling"""
        # Order by score DESC, then by last_submission ASC (earlier submission wins)
        users = User.query.filter(User.score > 0).order_by(
            User.score.desc(),
            User.last_submission.asc()
        ).all()
        
        leaderboard = []
        current_rank = 1
        
        for i, user in enumerate(users):
            # Handle ties
            if i > 0 and users[i-1].score == user.score:
                # Same score as previous user, keep same rank
                rank = leaderboard[-1]['rank']
            else:
                rank = current_rank
            
            leaderboard.append({
                'rank': rank,
                'user': user,
                'username': user.username,
                'score': user.score,
                'solved_count': len(user.get_solved_challenges()),
                'last_submission': user.last_submission
            })
            
            current_rank = i + 2  # Next unique rank
        
        return leaderboard
    
    @staticmethod
    def award_points_for_solve(user, challenge):
        """Award points to user for solving a challenge"""
        if user.has_solved(challenge.id):
            return 0  # Already solved
        
        # Calculate current points for the challenge
        points_awarded = ScoringSystem.calculate_challenge_points(challenge)
        
        # Create submission record
        submission = Submission(
            user_id=user.id,
            challenge_id=challenge.id,
            submitted_flag=challenge.flag,  # Store correct flag
            is_correct=True,
            points_awarded=points_awarded
        )
        
        # Update challenge solve count
        challenge.solve_count += 1
        
        # Recalculate challenge points after solve
        ScoringSystem.calculate_challenge_points(challenge)
        
        # Update user's last submission time
        from datetime import datetime
        user.last_submission = datetime.utcnow()
        
        db.session.add(submission)
        db.session.commit()
        
        # Recalculate user's total score
        user.calculate_score()
        db.session.commit()
        
        return points_awarded
    
    @staticmethod
    def apply_wrong_submission_penalty(user, challenge, submitted_flag, ip_address=None):
        """Apply penalty for wrong flag submission"""
        from config import Config
        
        penalty = Config.WRONG_FLAG_PENALTY
        
        # Create submission record
        submission = Submission(
            user_id=user.id,
            challenge_id=challenge.id,
            submitted_flag=submitted_flag,
            is_correct=False,
            points_awarded=-penalty,
            ip_address=ip_address
        )
        
        db.session.add(submission)
        db.session.commit()
        
        # Recalculate user's total score
        user.calculate_score()
        db.session.commit()
        
        return penalty