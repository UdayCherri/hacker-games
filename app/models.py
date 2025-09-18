from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import re
from app import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    score = db.Column(db.Integer, default=0, nullable=False)
    last_submission = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    submissions = db.relationship('Submission', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_solved_challenges(self):
        """Return list of challenge IDs this user has solved"""
        return [s.challenge_id for s in self.submissions.filter_by(is_correct=True).all()]
    
    def has_solved(self, challenge_id):
        """Check if user has solved a specific challenge"""
        return self.submissions.filter_by(challenge_id=challenge_id, is_correct=True).first() is not None
    
    def calculate_score(self):
        """Recalculate user's total score"""
        total_score = 0
        for submission in self.submissions.filter_by(is_correct=True).all():
            total_score += submission.points_awarded
        
        # Subtract penalties for wrong submissions
        wrong_submissions = self.submissions.filter_by(is_correct=False).count()
        total_score -= wrong_submissions * 5  # 5 point penalty per wrong submission
        
        self.score = max(0, total_score)
        return self.score
    
    def __repr__(self):
        return f'<User {self.username}>'

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    color = db.Column(db.String(7), default='#3B82F6')  # Hex color for UI
    
    # Relationships
    challenges = db.relationship('Challenge', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Challenge(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    flag = db.Column(db.String(200), nullable=False)
    base_points = db.Column(db.Integer, nullable=False, default=100)
    current_points = db.Column(db.Integer, nullable=False, default=100)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    author = db.Column(db.String(100))
    hints = db.Column(db.Text)  # JSON string of hints
    file_path = db.Column(db.String(200))  # Path to downloadable file
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    solve_count = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    submissions = db.relationship('Submission', backref='challenge', lazy='dynamic')
    
    def validate_flag(self, submitted_flag):
        """Validate submitted flag against the correct flag"""
        # Remove whitespace and make case-insensitive comparison
        clean_submitted = submitted_flag.strip()
        clean_correct = self.flag.strip()
        
        # Check if flag matches THT{...} format
        if not re.match(r'^THT\{.*\}$', clean_submitted):
            return False
            
        return clean_submitted == clean_correct
    
    def calculate_dynamic_points(self):
        """Calculate current points based on solve count"""
        from config import Config
        points = max(
            Config.MIN_CHALLENGE_POINTS,
            self.base_points - (self.solve_count * Config.POINTS_DECAY_RATE)
        )
        self.current_points = points
        return points
    
    def get_solvers(self):
        """Get list of users who solved this challenge"""
        return [s.user for s in self.submissions.filter_by(is_correct=True).all()]
    
    def __repr__(self):
        return f'<Challenge {self.name}>'

class Submission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    challenge_id = db.Column(db.Integer, db.ForeignKey('challenge.id'), nullable=False)
    submitted_flag = db.Column(db.String(200), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=False)
    points_awarded = db.Column(db.Integer, default=0)
    ip_address = db.Column(db.String(45))  # Support IPv6
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Submission {self.user.username} -> {self.challenge.name} ({self.is_correct})>'

class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    author = db.relationship('User', backref='announcements')
    
    def __repr__(self):
        return f'<Announcement {self.title}>'