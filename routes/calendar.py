from datetime import datetime, date
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from models import db, Task, Habit, HabitLog, StudyLog, HealthLog, Journal

calendar_bp = Blueprint('calendar', __name__)

@calendar_bp.route('/')
@login_required
def index():
    return render_template('calendar.html')

@calendar_bp.route('/details/<string:date_str>')
@login_required
def details(date_str):
    try:
        query_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400
        
    user_id = current_user.id
    
    # 1. Completed Tasks
    tasks = Task.query.filter(
        Task.user_id == user_id,
        Task.status == 'Completed',
        db.func.date(Task.completed_at) == query_date
    ).all()
    tasks_data = [{'title': t.title, 'category': t.category, 'points': t.points} for t in tasks]
    
    # 2. Completed Habits
    habits = HabitLog.query.join(Habit).filter(
        Habit.user_id == user_id,
        HabitLog.date == query_date,
        HabitLog.completed == True
    ).all()
    habits_data = [{'name': h.habit.name, 'points': h.habit.points} for h in habits]
    
    # 3. Study Logs
    study_logs = StudyLog.query.filter_by(
        user_id=user_id, date=query_date, completed=True
    ).all()
    study_data = [{'topic': s.topic, 'hours': s.hours, 'notes': s.notes} for s in study_logs]
    
    # 4. Journal Entry
    journal = Journal.query.filter_by(user_id=user_id, date=query_date).first()
    journal_data = None
    if journal:
        journal_data = {
            'notes': journal.notes,
            'gratitude': journal.gratitude,
            'wins': journal.wins,
            'mistakes': journal.mistakes,
            'tomorrow_plan': journal.tomorrow_plan
        }
        
    # 5. Health/Mood
    health = HealthLog.query.filter_by(user_id=user_id, date=query_date).first()
    mood = health.mood if health else None
    
    return jsonify({
        'date': date_str,
        'completed_tasks': tasks_data,
        'completed_habits': habits_data,
        'study_logs': study_data,
        'journal': journal_data,
        'mood': mood
    })
