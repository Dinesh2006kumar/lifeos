import random
from datetime import date, datetime
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db, Task, Schedule, Habit, HabitLog, HealthLog
from utils.ai_suggestions import generate_ai_suggestions
from utils.gamification import update_habit_streak, calculate_productivity_score

api_bp = Blueprint('api', __name__)

QUOTES = [
    {"text": "The secret of getting ahead is getting started.", "author": "Mark Twain"},
    {"text": "It always seems impossible until it's done.", "author": "Nelson Mandela"},
    {"text": "Your habits will determine your future.", "author": "Jack Canfield"},
    {"text": "Focus on being productive instead of busy.", "author": "Tim Ferriss"},
    {"text": "Code is like humor. When you have to explain it, it's bad.", "author": "Cory House"},
    {"text": "You do not rise to the level of your goals. You fall to the level of your systems.", "author": "James Clear"},
    {"text": "The only way to do great work is to love what you do.", "author": "Steve Jobs"},
    {"text": "Believe you can and you're halfway there.", "author": "Theodore Roosevelt"},
]

WEATHER_STATUSES = [
    {"temp": 24, "desc": "Partly Cloudy", "icon": "fa-cloud-sun"},
    {"temp": 28, "desc": "Sunny Skies", "icon": "fa-sun"},
    {"temp": 21, "desc": "Light Rain Shower", "icon": "fa-cloud-showers-heavy"},
    {"temp": 23, "desc": "Cool Breeze", "icon": "fa-wind"},
    {"temp": 25, "desc": "Overcast", "icon": "fa-cloud"},
]

@api_bp.route('/quote', methods=['GET'])
def get_quote():
    # Pick a pseudo-random quote based on the day of the year
    day_of_year = datetime.now().timetuple().tm_yday
    quote = QUOTES[day_of_year % len(QUOTES)]
    return jsonify(quote)

@api_bp.route('/weather', methods=['GET'])
def get_weather():
    # Mock weather using date/hour to keep it semi-dynamic
    day = datetime.now().day
    hour = datetime.now().hour
    weather = WEATHER_STATUSES[(day + hour) % len(WEATHER_STATUSES)]
    return jsonify(weather)

@api_bp.route('/ai_suggestions', methods=['GET'])
@login_required
def ai_suggestions():
    suggestions = generate_ai_suggestions(current_user.id)
    return jsonify(suggestions)

@api_bp.route('/quick_task_add', methods=['POST'])
@login_required
def quick_task_add():
    title = request.json.get('title', '').strip() if request.is_json else request.form.get('title', '').strip()
    if not title:
        return jsonify({'error': 'Title is required'}), 400
        
    task = Task(
        user_id=current_user.id,
        title=title,
        status='Pending',
        due_date=date.today(),
        points=10,
        priority='Medium',
        category='General'
    )
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        'id': task.id,
        'title': task.title,
        'status': task.status,
        'due_date': task.due_date.strftime('%Y-%m-%d'),
        'points': task.points
    })

@api_bp.route('/quick_task_toggle/<int:task_id>', methods=['POST'])
@login_required
def quick_task_toggle(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    if task.status == 'Pending':
        task.status = 'Completed'
        task.completed_at = datetime.utcnow()
        current_user.xp += task.points
    else:
        task.status = 'Pending'
        current_user.xp = max(0, current_user.xp - task.points)
        task.completed_at = None
        
    db.session.commit()
    return jsonify({
        'id': task.id,
        'status': task.status,
        'xp': current_user.xp,
        'level': current_user.level,
        'points_added': task.points if task.status == 'Completed' else -task.points
    })

@api_bp.route('/quick_schedule_toggle/<int:item_id>', methods=['POST'])
@login_required
def quick_schedule_toggle(item_id):
    item = Schedule.query.get_or_404(item_id)
    if item.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    item.completed = not item.completed
    points = 10
    
    if item.completed:
        current_user.xp += points
    else:
        current_user.xp = max(0, current_user.xp - points)
        
    db.session.commit()
    return jsonify({
        'id': item.id,
        'completed': item.completed,
        'xp': current_user.xp,
        'level': current_user.level,
        'points_added': points if item.completed else -points
    })

@api_bp.route('/quick_habit_toggle/<int:habit_id>', methods=['POST'])
@login_required
def quick_habit_toggle(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
        
    today_dt = date.today()
    log = HabitLog.query.filter_by(habit_id=habit.id, date=today_dt).first()
    
    if log:
        log.completed = not log.completed
    else:
        log = HabitLog(habit_id=habit.id, date=today_dt, completed=True)
        db.session.add(log)
        
    db.session.commit()
    update_habit_streak(habit)
    
    if log.completed:
        current_user.xp += habit.points
    else:
        current_user.xp = max(0, current_user.xp - habit.points)
        
    db.session.commit()
    return jsonify({
        'id': habit.id,
        'completed': log.completed,
        'streak': habit.streak,
        'xp': current_user.xp,
        'level': current_user.level,
        'points_added': habit.points if log.completed else -habit.points
    })

@api_bp.route('/quick_health_update', methods=['POST'])
@login_required
def quick_health_update():
    """Endpoint to update specific health logs asynchronously (like water intake)"""
    data = request.json or {}
    field = data.get('field')
    value = data.get('value')
    
    if field not in ['water_intake', 'sleep_hours', 'steps', 'exercise_time']:
        return jsonify({'error': 'Invalid field'}), 400
        
    today_dt = date.today()
    health = HealthLog.query.filter_by(user_id=current_user.id, date=today_dt).first()
    
    is_new = False
    if not health:
        health = HealthLog(user_id=current_user.id, date=today_dt)
        db.session.add(health)
        is_new = True
        
    # Increment or set value
    if field == 'water_intake':
        # E.g., add 0.25L water
        health.water_intake = round((health.water_intake or 0.0) + float(value), 2)
    elif field == 'sleep_hours':
        health.sleep_hours = float(value)
    elif field == 'steps':
        health.steps = int(value)
    elif field == 'exercise_time':
        health.exercise_time = int(value)
        
    if is_new:
        current_user.xp += 5
        
    db.session.commit()
    
    # Recalculate score for response
    today_score = calculate_productivity_score(current_user.id, today_dt)
    
    return jsonify({
        'field': field,
        'value': getattr(health, field),
        'xp': current_user.xp,
        'today_score': today_score
    })
