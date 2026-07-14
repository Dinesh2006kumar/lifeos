from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, HealthLog

health_bp = Blueprint('health', __name__)

@health_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    user_id = current_user.id
    today_dt = date.today()
    
    if request.method == 'POST':
        date_str = request.form.get('date', '').strip()
        sleep_hours_str = request.form.get('sleep_hours', '0.0')
        water_intake_str = request.form.get('water_intake', '0.0')
        calories_str = request.form.get('calories', '0')
        weight_str = request.form.get('weight', '0.0')
        exercise_time_str = request.form.get('exercise_time', '0')
        steps_str = request.form.get('steps', '0')
        mood = request.form.get('mood', 'Neutral')
        
        try:
            log_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            log_date = today_dt
            
        try:
            sleep_hours = float(sleep_hours_str)
            water_intake = float(water_intake_str)
            calories = int(calories_str)
            weight = float(weight_str)
            exercise_time = int(exercise_time_str)
            steps = int(steps_str)
        except ValueError:
            flash('Invalid numeric inputs.', 'danger')
            return redirect(url_for('health.index'))
            
        # Get or create today's health log
        log = HealthLog.query.filter_by(user_id=user_id, date=log_date).first()
        is_new = False
        if not log:
            log = HealthLog(user_id=user_id, date=log_date)
            db.session.add(log)
            is_new = True
            
        # Update metrics
        log.sleep_hours = sleep_hours
        log.water_intake = water_intake
        log.calories = calories
        log.weight = weight
        log.exercise_time = exercise_time
        log.steps = steps
        log.mood = mood
        
        # Award XP for recording health log (once a day)
        if is_new:
            current_user.xp += 10
            flash('Health logged! +10 XP', 'success')
        else:
            flash('Health log updated successfully!', 'success')
            
        db.session.commit()
        return redirect(url_for('health.index', date=date_str))
        
    # GET request
    selected_date_str = request.args.get('date')
    if selected_date_str:
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today_dt
    else:
        selected_date = today_dt
        
    health_log = HealthLog.query.filter_by(user_id=user_id, date=selected_date).first()
    
    # Fetch historical data for charts (last 7 days)
    history_logs = HealthLog.query.filter(
        HealthLog.user_id == user_id,
        HealthLog.date >= today_dt - timedelta(days=6)
    ).order_by(HealthLog.date.asc()).all()
    
    return render_template(
        'health.html',
        health_log=health_log,
        history_logs=history_logs,
        selected_date=selected_date,
        selected_date_str=selected_date.strftime('%Y-%m-%d'),
        today_date_str=today_dt.strftime('%Y-%m-%d')
    )
