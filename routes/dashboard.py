from datetime import date
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Task, Schedule, Habit, HabitLog, StudyLog, HealthLog, Achievement
from utils.gamification import (
    calculate_productivity_score,
    get_average_productivity_score,
    calculate_habit_streak,
    check_and_unlock_achievements
)

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    today_dt = date.today()
    user_id = current_user.id
    
    # Check for achievements
    check_and_unlock_achievements(current_user)
    
    # 1. Schedule Data
    today_schedules = Schedule.query.filter_by(user_id=user_id, date=today_dt).order_by(Schedule.time).all()
    total_schedules = len(today_schedules)
    completed_schedules = sum(1 for s in today_schedules if s.completed)
    
    # 2. Task Data
    today_tasks = Task.query.filter_by(user_id=user_id, due_date=today_dt).all()
    total_tasks = len(today_tasks)
    completed_tasks = sum(1 for t in today_tasks if t.status == 'Completed')
    pending_tasks = total_tasks - completed_tasks
    
    # 3. Habit Data
    all_habits = Habit.query.filter_by(user_id=user_id).all()
    total_habits = len(all_habits)
    
    # Count habits completed today
    completed_habits_count = HabitLog.query.join(Habit).filter(
        Habit.user_id == user_id,
        HabitLog.date == today_dt,
        HabitLog.completed == True
    ).count()
    
    # 4. Productivity Score & Averages
    today_score = calculate_productivity_score(user_id, today_dt)
    weekly_avg = get_average_productivity_score(user_id, 7)
    monthly_avg = get_average_productivity_score(user_id, 30)
    
    # 5. Streak Data
    habit_streak = calculate_habit_streak(user_id)
    # Weekly streak can be represented as active weeks, or we can use the habit streak itself.
    # We will show the habit streak as the "Current Streak", and mock/calculate weekly & monthly multipliers
    weekly_streak = int(habit_streak / 7)
    monthly_streak = int(habit_streak / 30)
    
    # 6. Overall Today's Completion Percentage
    total_items = total_schedules + total_tasks + total_habits
    completed_items = completed_schedules + completed_tasks + completed_habits_count
    completion_percentage = int((completed_items / total_items * 100)) if total_items > 0 else 0
    
    # 7. Study Hours
    study_hours = db.session.query(func.sum(StudyLog.hours)).filter_by(
        user_id=user_id, date=today_dt, completed=True
    ).scalar() or 0.0
    
    # 8. Health Statistics
    health = HealthLog.query.filter_by(user_id=user_id, date=today_dt).first()
    workout_time = health.exercise_time if health else 0
    water_intake = health.water_intake if health else 0.0
    sleep_hours = health.sleep_hours if health else 0.0
    mood = health.mood if health else 'Neutral'
    
    # Recent achievements
    recent_achievements = Achievement.query.filter_by(user_id=user_id).order_by(Achievement.unlocked_at.desc()).limit(3).all()

    # Progress Ring & Greeting Time context
    # Get current local hour on server for greeting
    from datetime import datetime
    import pytz
    # Default to 12 if error, but standard timezone calculation is good
    now_hour = datetime.now().hour
    if now_hour < 12:
        greeting = "Good Morning"
    elif now_hour < 18:
        greeting = "Good Afternoon"
    else:
        greeting = "Good Evening"

    return render_template(
        'dashboard.html',
        greeting=greeting,
        today_date=today_dt.strftime('%B %d, %Y'),
        today_schedules=today_schedules,
        today_tasks=today_tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        study_hours=study_hours,
        workout_time=workout_time,
        water_intake=water_intake,
        sleep_hours=sleep_hours,
        mood=mood,
        today_score=today_score,
        weekly_avg=weekly_avg,
        monthly_avg=monthly_avg,
        habit_streak=habit_streak,
        weekly_streak=weekly_streak,
        monthly_streak=monthly_streak,
        completion_percentage=completion_percentage,
        recent_achievements=recent_achievements,
        total_habits=total_habits,
        completed_habits_count=completed_habits_count
    )
