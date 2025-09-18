from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.admin import bp
from app.admin.forms import ChallengeForm, CategoryForm, UserManagementForm, AnnouncementForm
from app.models import User, Challenge, Category, Submission, Announcement
from functools import wraps
import os
import json

def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Admin access required', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@bp.route('/')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with overview stats"""
    stats = {
        'total_users': User.query.count(),
        'total_challenges': Challenge.query.count(),
        'active_challenges': Challenge.query.filter_by(is_active=True).count(),
        'total_submissions': Submission.query.count(),
        'correct_submissions': Submission.query.filter_by(is_correct=True).count()
    }
    
    # Recent submissions
    recent_submissions = Submission.query.order_by(
        Submission.submitted_at.desc()
    ).limit(10).all()
    
    return render_template('admin/dashboard.html', 
                         title='Admin Dashboard',
                         stats=stats,
                         recent_submissions=recent_submissions)

@bp.route('/challenges')
@login_required
@admin_required
def challenges():
    """List all challenges for management"""
    challenges = Challenge.query.order_by(Challenge.created_at.desc()).all()
    return render_template('admin/challenges.html', 
                         title='Manage Challenges',
                         challenges=challenges)

@bp.route('/challenge/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_challenge():
    """Create new challenge"""
    form = ChallengeForm()
    
    if form.validate_on_submit():
        challenge = Challenge(
            name=form.name.data,
            description=form.description.data,
            flag=form.flag.data,
            base_points=form.base_points.data,
            current_points=form.base_points.data,
            category_id=form.category_id.data,
            author=form.author.data,
            hints=form.hints.data,
            is_active=form.is_active.data
        )
        
        # Handle file upload
        if form.challenge_file.data:
            filename = secure_filename(form.challenge_file.data.filename)
            if filename:
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                form.challenge_file.data.save(upload_path)
                challenge.file_path = filename
        
        db.session.add(challenge)
        db.session.commit()
        flash('Challenge created successfully!', 'success')
        return redirect(url_for('admin.challenges'))
    
    return render_template('admin/challenge_form.html', 
                         title='New Challenge',
                         form=form)

@bp.route('/challenge/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_challenge(id):
    """Edit existing challenge"""
    challenge = Challenge.query.get_or_404(id)
    form = ChallengeForm(obj=challenge)
    
    if form.validate_on_submit():
        challenge.name = form.name.data
        challenge.description = form.description.data
        challenge.flag = form.flag.data
        challenge.base_points = form.base_points.data
        challenge.category_id = form.category_id.data
        challenge.author = form.author.data
        challenge.hints = form.hints.data
        challenge.is_active = form.is_active.data
        
        # Handle file upload
        if form.challenge_file.data:
            filename = secure_filename(form.challenge_file.data.filename)
            if filename:
                upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                form.challenge_file.data.save(upload_path)
                challenge.file_path = filename
        
        # Recalculate current points
        challenge.calculate_dynamic_points()
        
        db.session.commit()
        flash('Challenge updated successfully!', 'success')
        return redirect(url_for('admin.challenges'))
    
    return render_template('admin/challenge_form.html', 
                         title='Edit Challenge',
                         form=form,
                         challenge=challenge)

@bp.route('/challenge/<int:id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_challenge(id):
    """Delete challenge"""
    challenge = Challenge.query.get_or_404(id)
    
    # Delete associated submissions
    Submission.query.filter_by(challenge_id=id).delete()
    
    # Delete file if exists
    if challenge.file_path:
        try:
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], challenge.file_path)
            if os.path.exists(file_path):
                os.remove(file_path)
        except:
            pass
    
    db.session.delete(challenge)
    db.session.commit()
    flash('Challenge deleted successfully!', 'success')
    return redirect(url_for('admin.challenges'))

@bp.route('/categories')
@login_required
@admin_required
def categories():
    """Manage challenge categories"""
    categories = Category.query.all()
    return render_template('admin/categories.html',
                         title='Manage Categories',
                         categories=categories)

@bp.route('/category/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_category():
    """Create new category"""
    form = CategoryForm()
    
    if form.validate_on_submit():
        category = Category(
            name=form.name.data,
            description=form.description.data,
            color=form.color.data or '#3B82F6'
        )
        db.session.add(category)
        db.session.commit()
        flash('Category created successfully!', 'success')
        return redirect(url_for('admin.categories'))
    
    return render_template('admin/category_form.html',
                         title='New Category',
                         form=form)

@bp.route('/users')
@login_required
@admin_required
def users():
    """Manage users"""
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html',
                         title='Manage Users',
                         users=users)

@bp.route('/user/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(id):
    """Edit user"""
    user = User.query.get_or_404(id)
    form = UserManagementForm(obj=user)
    
    if form.validate_on_submit():
        if form.username.data:
            user.username = form.username.data
        user.is_admin = form.is_admin.data
        db.session.commit()
        flash('User updated successfully!', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/user_form.html',
                         title='Edit User',
                         form=form,
                         user=user)

@bp.route('/submissions')
@login_required
@admin_required
def submissions():
    """View all submissions"""
    page = request.args.get('page', 1, type=int)
    submissions = Submission.query.order_by(
        Submission.submitted_at.desc()
    ).paginate(page=page, per_page=50, error_out=False)
    
    return render_template('admin/submissions.html',
                         title='All Submissions',
                         submissions=submissions)