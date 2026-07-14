from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Goal

goal_bp = Blueprint('goal', __name__)

@goal_bp.route('/', methods=['GET'])
@login_required
def index():
    goals = Goal.query.filter_by(user_id=current_user.id).order_by(Goal.deadline).all()
    
    # Categorize goals by type
    goals_by_type = {
        'Daily': [g for g in goals if g.type == 'Daily'],
        'Weekly': [g for g in goals if g.type == 'Weekly'],
        'Monthly': [g for g in goals if g.type == 'Monthly'],
        'Yearly': [g for g in goals if g.type == 'Yearly']
    }
    
    return render_template('goals.html', goals_by_type=goals_by_type)

@goal_bp.route('/add', methods=['POST'])
@login_required
def add():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    deadline_str = request.form.get('deadline', '').strip()
    priority = request.form.get('priority', 'Medium')
    goal_type = request.form.get('type', 'Daily')
    
    if not title or not deadline_str:
        flash('Title and deadline are required.', 'danger')
        return redirect(url_for('goal.index'))
        
    try:
        deadline = datetime.strptime(deadline_str, '%Y-%m-%d').date()
    except ValueError:
        deadline = date.today()
        
    new_goal = Goal(
        user_id=current_user.id,
        title=title,
        description=description,
        deadline=deadline,
        priority=priority,
        type=goal_type,
        status='Pending',
        progress=0
    )
    db.session.add(new_goal)
    db.session.commit()
    flash(f'{goal_type} goal "{title}" added!', 'success')
    return redirect(url_for('goal.index'))

@goal_bp.route('/update/<int:goal_id>', methods=['POST'])
@login_required
def update(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        return redirect(url_for('goal.index'))
        
    progress_str = request.form.get('progress', '0')
    status = request.form.get('status', 'Pending')
    
    try:
        progress = int(progress_str)
    except ValueError:
        progress = 0
        
    progress = max(0, min(100, progress))
    if progress == 100:
        status = 'Completed'
        
    # Check if this update completes the goal and awards XP
    xp_award = 0
    if status == 'Completed' and goal.status != 'Completed':
        # Award XP based on goal type
        if goal.type == 'Daily':
            xp_award = 50
        elif goal.type == 'Weekly':
            xp_award = 100
        elif goal.type == 'Monthly':
            xp_award = 200
        elif goal.type == 'Yearly':
            xp_award = 500
        current_user.xp += xp_award
        flash(f'Goal Completed! +{xp_award} XP', 'success')
    elif status != 'Completed' and goal.status == 'Completed':
        # Deduct XP if goal was completed and is now undone
        if goal.type == 'Daily':
            xp_award = 50
        elif goal.type == 'Weekly':
            xp_award = 100
        elif goal.type == 'Monthly':
            xp_award = 200
        elif goal.type == 'Yearly':
            xp_award = 500
        current_user.xp = max(0, current_user.xp - xp_award)
        flash('Goal marked incomplete.', 'info')
        
    goal.progress = progress
    goal.status = status
    db.session.commit()
    return redirect(url_for('goal.index'))

@goal_bp.route('/delete/<int:goal_id>', methods=['POST'])
@login_required
def delete(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        return redirect(url_for('goal.index'))
        
    db.session.delete(goal)
    db.session.commit()
    flash('Goal deleted successfully.', 'info')
    return redirect(url_for('goal.index'))
