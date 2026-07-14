from datetime import datetime, date, timedelta
from sqlalchemy import func
from models import db, User, Task, Schedule, Habit, HabitLog, StudyLog, HealthLog, Achievement

def calculate_productivity_score(user_id, target_date):
    """
    Calculate productivity score for a specific user on a specific date.
    Tasks completed: +10 XP
    Schedules completed: +10 XP
    Habits completed: +points defined on habit (typically 10-20 XP)
    Study logged: +15 XP per hour
    Health logs:
      - Sleep >= 7 hours: +10 XP
      - Water >= 3.0 Liters: +15 XP
      - Exercise > 0 mins: +15 XP
      - Steps > 5000: +10 XP, Steps > 10000: +20 XP
    Journal saved: +10 XP
    """
    score = 0
    
    # 1. Tasks completed on target_date
    completed_tasks = Task.query.filter(
        Task.user_id == user_id,
        Task.status == 'Completed',
        func.date(Task.completed_at) == target_date
    ).all()
    score += sum(t.points for t in completed_tasks)
    
    # 2. Schedules completed on target_date
    completed_schedules = Schedule.query.filter(
        Schedule.user_id == user_id,
        Schedule.completed == True,
        Schedule.date == target_date
    ).all()
    score += len(completed_schedules) * 10
    
    # 3. Habits completed on target_date
    habit_logs = HabitLog.query.join(Habit).filter(
        Habit.user_id == user_id,
        HabitLog.date == target_date,
        HabitLog.completed == True
    ).all()
    score += sum(hl.habit.points for hl in habit_logs)
    
    # 4. Study hours logged on target_date
    study_logs = StudyLog.query.filter(
        StudyLog.user_id == user_id,
        StudyLog.date == target_date,
        StudyLog.completed == True
    ).all()
    score += int(sum(sl.hours for sl in study_logs) * 15)
    
    # 5. Health tracker stats
    health = HealthLog.query.filter_by(user_id=user_id, date=target_date).first()
    if health:
        if health.sleep_hours >= 7:
            score += 10
        elif health.sleep_hours > 0:
            score += 5
            
        if health.water_intake >= 3.0:
            score += 15
        elif health.water_intake > 0:
            score += 5
            
        if health.exercise_time > 0:
            score += 15
            
        if health.steps >= 10000:
            score += 20
        elif health.steps >= 5000:
            score += 10
            
    # 6. Journal entries
    from models.journal import Journal
    journal = Journal.query.filter_by(user_id=user_id, date=target_date).first()
    if journal and (journal.notes or journal.gratitude):
        score += 10
        
    return score

def get_average_productivity_score(user_id, days=7):
    """Calculate the average productivity score for the last N days."""
    today_dt = date.today()
    total_score = 0
    for i in range(days):
        d = today_dt - timedelta(days=i)
        total_score += calculate_productivity_score(user_id, d)
    return round(total_score / days, 1)

def check_and_unlock_achievements(user):
    """
    Check conditions and unlock achievements for a user.
    Returns a list of newly unlocked achievements.
    """
    unlocked_list = []
    
    # Define achievements to check
    # 1. 7-Day Streak
    # 2. 30-Day Streak
    # 3. 100 Hours Studied
    # 4. 1000 Points (XP)
    # 5. Health Champion (logged sleep, water, steps for 5 days)
    
    existing_titles = [a.title for a in Achievement.query.filter_by(user_id=user.id).all()]
    
    # Check 1000 Points
    if "Novice Tracker" not in existing_titles and user.xp >= 1000:
        new_achievement = Achievement(
            user_id=user.id,
            title="Novice Tracker",
            description="Accumulate 1,000 XP in LifeOS.",
            icon="fa-award",
            xp_reward=150
        )
        db.session.add(new_achievement)
        user.xp += 150
        unlocked_list.append(new_achievement)
        
    if "Elite Productivity Champion" not in existing_titles and user.xp >= 5000:
        new_achievement = Achievement(
            user_id=user.id,
            title="Elite Productivity Champion",
            description="Accumulate 5,000 XP in LifeOS.",
            icon="fa-trophy",
            xp_reward=500
        )
        db.session.add(new_achievement)
        user.xp += 500
        unlocked_list.append(new_achievement)

    # Check Study Hours
    total_study_hours = db.session.query(func.sum(StudyLog.hours)).filter_by(user_id=user.id, completed=True).scalar() or 0
    if "Knowledge Seeker" not in existing_titles and total_study_hours >= 10:
        new_achievement = Achievement(
            user_id=user.id,
            title="Knowledge Seeker",
            description="Log 10 total study hours.",
            icon="fa-book-open",
            xp_reward=100
        )
        db.session.add(new_achievement)
        user.xp += 100
        unlocked_list.append(new_achievement)
        
    if "Master Scholar" not in existing_titles and total_study_hours >= 100:
        new_achievement = Achievement(
            user_id=user.id,
            title="Master Scholar",
            description="Log 100 total study hours.",
            icon="fa-graduation-cap",
            xp_reward=500
        )
        db.session.add(new_achievement)
        user.xp += 500
        unlocked_list.append(new_achievement)

    # Streak Checks (Habit streak or general active streak)
    active_streak = calculate_habit_streak(user.id)
    if "Habit Builder" not in existing_titles and active_streak >= 7:
        new_achievement = Achievement(
            user_id=user.id,
            title="Habit Builder",
            description="Achieve a 7-day habit completion streak.",
            icon="fa-fire",
            xp_reward=200
        )
        db.session.add(new_achievement)
        user.xp += 200
        unlocked_list.append(new_achievement)
        
    if "Unstoppable Force" not in existing_titles and active_streak >= 30:
        new_achievement = Achievement(
            user_id=user.id,
            title="Unstoppable Force",
            description="Achieve a 30-day habit completion streak.",
            icon="fa-meteor",
            xp_reward=1000
        )
        db.session.add(new_achievement)
        user.xp += 1000
        unlocked_list.append(new_achievement)
        
    # Check level up
    old_level = user.level
    new_level = int(user.xp / 1000) + 1
    if new_level > old_level:
        user.level = new_level
        # Add special level up achievements
        level_up_achievement = Achievement(
            user_id=user.id,
            title=f"Reached Level {new_level}",
            description=f"Leveled up to Level {new_level}! Keep up the momentum.",
            icon="fa-arrow-up-right-dots",
            xp_reward=100
        )
        db.session.add(level_up_achievement)
        unlocked_list.append(level_up_achievement)

    db.session.commit()
    return unlocked_list

def calculate_habit_streak(user_id):
    """
    Calculate user's current habit completion streak.
    Defined as consecutive days (counting backwards from today/yesterday) 
    where at least one habit was completed.
    """
    # Get all distinct habit log dates where completed = True
    dates = db.session.query(HabitLog.date).join(Habit).filter(
        Habit.user_id == user_id,
        HabitLog.completed == True
    ).distinct().order_by(HabitLog.date.desc()).all()
    
    dates = [d[0] for d in dates]
    if not dates:
        return 0
        
    today_val = date.today()
    yesterday_val = today_val - timedelta(days=1)
    
    # If the user completed nothing today AND nothing yesterday, streak is broken (0)
    if dates[0] != today_val and dates[0] != yesterday_val:
        return 0
        
    streak = 1
    current_date = dates[0]
    
    for next_date in dates[1:]:
        if current_date - next_date == timedelta(days=1):
            streak += 1
            current_date = next_date
        elif current_date - next_date == timedelta(days=0):
            continue
        else:
            # Streak broken
            break
            
    return streak

def update_habit_streak(habit):
    """
    Recalculate and update the streak and max_streak for a given habit
    based on its HabitLog completion history.
    """
    # Fetch all dates where this habit was completed, ordered by date descending
    logs = HabitLog.query.filter_by(habit_id=habit.id, completed=True).order_by(HabitLog.date.desc()).all()
    if not logs:
        habit.streak = 0
        habit.last_completed = None
        db.session.commit()
        return
        
    dates = [log.date for log in logs]
    today_val = date.today()
    yesterday_val = today_val - timedelta(days=1)
    
    # If not completed today AND not completed yesterday, streak is broken (0)
    if dates[0] != today_val and dates[0] != yesterday_val:
        habit.streak = 0
        habit.last_completed = dates[0]
    else:
        streak = 1
        current_date = dates[0]
        for next_date in dates[1:]:
            if current_date - next_date == timedelta(days=1):
                streak += 1
                current_date = next_date
            elif current_date - next_date == timedelta(days=0):
                continue
            else:
                break
        habit.streak = streak
        habit.last_completed = dates[0]
        
    if habit.streak > habit.max_streak:
        habit.max_streak = habit.streak
        
    db.session.commit()

