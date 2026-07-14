from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Habit, HabitLog

habit_bp = Blueprint('habit', __name__)

from utils.gamification import update_habit_streak

@habit_bp.route('/', methods=['GET'])
@login_required
def index():
    selected_date_str = request.args.get('date')
    if selected_date_str:
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()
        
    habits = Habit.query.filter_by(user_id=current_user.id).all()
    
    # Map each habit to its completion status on the selected date
    habit_status = {}
    for h in habits:
        log = HabitLog.query.filter_by(habit_id=h.id, date=selected_date).first()
        habit_status[h.id] = log.completed if log else False
        
        # Calculate completion percentage for each habit (completed days / total days since creation)
        total_logs = HabitLog.query.filter_by(habit_id=h.id).count()
        completed_logs = HabitLog.query.filter_by(habit_id=h.id, completed=True).count()
        h.completion_rate = int((completed_logs / total_logs * 100)) if total_logs > 0 else 0
        
    return render_template(
        'habits.html',
        habits=habits,
        habit_status=habit_status,
        selected_date=selected_date,
        selected_date_str=selected_date.strftime('%Y-%m-%d')
    )

@habit_bp.route('/add', methods=['POST'])
@login_required
def add():
    name = request.form.get('name', '').strip()
    points_str = request.form.get('points', '10')
    date_str = request.form.get('date', '').strip()
    
    if not name:
        flash('Habit name is required.', 'danger')
        return redirect(url_for('habit.index', date=date_str))
        
    try:
        points = int(points_str)
    except ValueError:
        points = 10
        
    new_habit = Habit(
        user_id=current_user.id,
        name=name,
        points=points,
        is_custom=True
    )
    db.session.add(new_habit)
    db.session.commit()
    flash(f'Custom habit "{name}" created!', 'success')
    return redirect(url_for('habit.index', date=date_str))

@habit_bp.route('/toggle/<int:habit_id>', methods=['POST'])
@login_required
def toggle(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        return redirect(url_for('habit.index'))
        
    date_str = request.form.get('date', '').strip()
    try:
        log_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        log_date = date.today()
        
    log = HabitLog.query.filter_by(habit_id=habit.id, date=log_date).first()
    
    if log:
        log.completed = not log.completed
    else:
        log = HabitLog(habit_id=habit.id, date=log_date, completed=True)
        db.session.add(log)
        
    db.session.commit()
    
    # Update streak metrics
    update_habit_streak(habit)
    
    # Adjust user XP based on completion
    if log.completed:
        current_user.xp += habit.points
        # Add streak bonus: +2 XP per day of current streak (up to +50 XP max bonus)
        streak_bonus = min(50, habit.streak * 2)
        current_user.xp += streak_bonus
        flash(f'Habit checked! +{habit.points} XP +{streak_bonus} XP Streak Bonus', 'success')
    else:
        current_user.xp = max(0, current_user.xp - habit.points)
        flash('Habit unchecked.', 'info')
        
    db.session.commit()
    
    return redirect(url_for('habit.index', date=date_str))

@habit_bp.route('/delete/<int:habit_id>', methods=['POST'])
@login_required
def delete(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        return redirect(url_for('habit.index'))
        
    db.session.delete(habit)
    db.session.commit()
    flash('Habit deleted successfully.', 'info')
    return redirect(url_for('habit.index'))
