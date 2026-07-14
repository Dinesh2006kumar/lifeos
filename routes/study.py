from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, StudyLog

study_bp = Blueprint('study', __name__)

@study_bp.route('/', methods=['GET'])
@login_required
def index():
    logs = StudyLog.query.filter_by(user_id=current_user.id).order_by(StudyLog.date.desc()).all()
    
    # Calculate totals
    total_hours = db.session.query(func.sum(StudyLog.hours)).filter_by(
        user_id=current_user.id, completed=True
    ).scalar() or 0.0
    
    # Study topics options list
    topics = ["Python", "Java", "SQL", "Power BI", "Machine Learning", "AI", "Projects"]
    
    return render_template(
        'study.html',
        logs=logs,
        total_hours=round(total_hours, 1),
        topics=topics,
        today_date_str=date.today().strftime('%Y-%m-%d')
    )

@study_bp.route('/add', methods=['POST'])
@login_required
def add():
    topic = request.form.get('topic', '').strip()
    hours_str = request.form.get('hours', '0.0')
    notes = request.form.get('notes', '').strip()
    date_str = request.form.get('date', '').strip()
    completed = True if request.form.get('completed') else False
    
    if not topic or not hours_str:
        flash('Topic and hours are required.', 'danger')
        return redirect(url_for('study.index'))
        
    try:
        hours = float(hours_str)
    except ValueError:
        hours = 0.0
        
    try:
        log_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        log_date = date.today()
        
    new_log = StudyLog(
        user_id=current_user.id,
        topic=topic,
        hours=hours,
        notes=notes,
        date=log_date,
        completed=completed
    )
    db.session.add(new_log)
    
    # Award XP if completed
    if completed and hours > 0:
        xp_earned = int(hours * 15)
        current_user.xp += xp_earned
        flash(f'Study hours logged! +{xp_earned} XP', 'success')
        
    db.session.commit()
    return redirect(url_for('study.index'))

@study_bp.route('/toggle/<int:log_id>', methods=['POST'])
@login_required
def toggle(log_id):
    log = StudyLog.query.get_or_404(log_id)
    if log.user_id != current_user.id:
        return redirect(url_for('study.index'))
        
    log.completed = not log.completed
    
    # Recalculate XP
    xp_earned = int(log.hours * 15)
    if log.completed:
        current_user.xp += xp_earned
        flash(f'Topic completed! +{xp_earned} XP', 'success')
    else:
        current_user.xp = max(0, current_user.xp - xp_earned)
        flash('Topic marked incomplete.', 'info')
        
    db.session.commit()
    return redirect(url_for('study.index'))

@study_bp.route('/delete/<int:log_id>', methods=['POST'])
@login_required
def delete(log_id):
    log = StudyLog.query.get_or_404(log_id)
    if log.user_id != current_user.id:
        return redirect(url_for('study.index'))
        
    if log.completed:
        xp_earned = int(log.hours * 15)
        current_user.xp = max(0, current_user.xp - xp_earned)
        
    db.session.delete(log)
    db.session.commit()
    flash('Study log deleted.', 'info')
    return redirect(url_for('study.index'))
