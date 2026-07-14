from datetime import date, datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Schedule

schedule_bp = Blueprint('schedule', __name__)

@schedule_bp.route('/', methods=['GET'])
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
        
    schedules = Schedule.query.filter_by(user_id=current_user.id, date=selected_date).order_by(Schedule.time).all()
    return render_template(
        'schedule.html',
        schedules=schedules,
        selected_date=selected_date,
        selected_date_str=selected_date.strftime('%Y-%m-%d')
    )

@schedule_bp.route('/add', methods=['POST'])
@login_required
def add():
    task_name = request.form.get('task_name', '').strip()
    time_str = request.form.get('time', '').strip()  # e.g. "07:00"
    category = request.form.get('category', 'Routine')
    priority = request.form.get('priority', 'Medium')
    reminder = True if request.form.get('reminder') else False
    date_str = request.form.get('date', '').strip()
    
    if not task_name or not time_str:
        flash('Task name and time are required.', 'danger')
        return redirect(url_for('schedule.index', date=date_str))
        
    try:
        # Convert time_str (HH:MM 24h or HH:MM AM/PM) to a standard readable format
        # If HH:MM is input from standard HTML5 time picker:
        time_obj = datetime.strptime(time_str, '%H:%M')
        time_formatted = time_obj.strftime('%I:%M %p')
    except ValueError:
        time_formatted = time_str # Fallback to whatever string was sent
        
    try:
        schedule_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        schedule_date = date.today()
        
    new_item = Schedule(
        user_id=current_user.id,
        task_name=task_name,
        time=time_formatted,
        category=category,
        priority=priority,
        reminder=reminder,
        date=schedule_date
    )
    db.session.add(new_item)
    db.session.commit()
    flash('Schedule item added successfully!', 'success')
    return redirect(url_for('schedule.index', date=date_str))

@schedule_bp.route('/toggle/<int:item_id>', methods=['POST'])
@login_required
def toggle(item_id):
    item = Schedule.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        return redirect(url_for('schedule.index'))
        
    item.completed = not item.completed
    
    # If completed, reward XP
    if item.completed:
        current_user.xp += 10
        flash('Task completed! +10 XP', 'success')
    else:
        current_user.xp = max(0, current_user.xp - 10)
        flash('Task marked pending.', 'info')
        
    db.session.commit()
    
    # Redirect to the date of the schedule item
    return redirect(url_for('schedule.index', date=item.date.strftime('%Y-%m-%d')))

@schedule_bp.route('/delete/<int:item_id>', methods=['POST'])
@login_required
def delete(item_id):
    item = Schedule.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        return redirect(url_for('schedule.index'))
        
    # Deduct XP if deleting a completed task
    if item.completed:
        current_user.xp = max(0, current_user.xp - 10)
        
    db.session.delete(item)
    db.session.commit()
    flash('Schedule item deleted successfully.', 'info')
    return redirect(url_for('schedule.index', date=item.date.strftime('%Y-%m-%d')))
