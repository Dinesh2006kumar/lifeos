from datetime import date, timedelta
from sqlalchemy import func
from models import db, Task, Schedule, Habit, HabitLog, StudyLog, HealthLog

def generate_ai_suggestions(user_id):
    """
    Evaluate user performance across sleep, water, habits, study logs, and tasks
    over the past 7 days and generate a list of actionable advice cards.
    """
    suggestions = []
    today_dt = date.today()
    seven_days_ago = today_dt - timedelta(days=6)
    
    # 1. Evaluate Sleep
    health_logs = HealthLog.query.filter(
        HealthLog.user_id == user_id,
        HealthLog.date >= seven_days_ago
    ).all()
    
    if health_logs:
        avg_sleep = sum(h.sleep_hours for h in health_logs) / len(health_logs)
        if avg_sleep < 7.0:
            suggestions.append({
                "type": "health",
                "title": "Optimize Sleep",
                "icon": "fa-bed",
                "text": f"Your weekly sleep average is {avg_sleep:.1f} hours, which is below the recommended 7-8 hours. Try winding down 30 minutes earlier.",
                "color": "rose"
            })
        elif avg_sleep >= 8.5:
            suggestions.append({
                "type": "health",
                "title": "Sleep Efficiency",
                "icon": "fa-circle-check",
                "text": f"Great job maintaining {avg_sleep:.1f} hours of sleep on average this week. You're well-rested!",
                "color": "emerald"
            })
            
        # 2. Evaluate Water
        avg_water = sum(h.water_intake for h in health_logs) / len(health_logs)
        if avg_water < 2.5:
            suggestions.append({
                "type": "health",
                "title": "Increase Hydration",
                "icon": "fa-droplet",
                "text": f"You logged an average of {avg_water:.1f}L of water. Aim for at least 3.0L to boost metabolic rate and stay focused.",
                "color": "blue"
            })
            
        # 3. Evaluate Steps
        avg_steps = sum(h.steps for h in health_logs) / len(health_logs)
        if avg_steps < 6000:
            suggestions.append({
                "type": "health",
                "title": "Increase Daily Activity",
                "icon": "fa-shoe-prints",
                "text": f"Your daily step count average is {int(avg_steps)}. Add a 15-minute brisk walk to reach the active baseline of 8,000 steps.",
                "color": "amber"
            })
    else:
        suggestions.append({
            "type": "health",
            "title": "Health Logging",
            "icon": "fa-heart-pulse",
            "text": "Start logging your sleep and water intake daily in the Health section to unlock personalized health trends.",
            "color": "blue"
        })
        
    # 4. Evaluate Study Logs
    study_logs = StudyLog.query.filter(
        StudyLog.user_id == user_id,
        StudyLog.date >= seven_days_ago,
        StudyLog.completed == True
    ).all()
    
    if study_logs:
        total_hours = sum(s.hours for s in study_logs)
        # Topics breakdown
        topics_hours = {}
        for s in study_logs:
            topics_hours[s.topic] = topics_hours.get(s.topic, 0) + s.hours
            
        suggestions.append({
            "type": "study",
            "title": "Study Progress Tracker",
            "icon": "fa-graduation-cap",
            "text": f"You studied for {total_hours:.1f} hours this week. Your most studied topic was '{max(topics_hours, key=topics_hours.get)}'. Keep it up!",
            "color": "purple"
        })
        
        # Check if they study Java/Python but missing SQL
        if "SQL" not in topics_hours and ("Python" in topics_hours or "Java" in topics_hours):
            suggestions.append({
                "type": "study",
                "title": "Diversify Study Focus",
                "icon": "fa-database",
                "text": "You haven't logged SQL study this week. Consider spending 1 hour on SQL queries to balance backend and database skills.",
                "color": "amber"
            })
    else:
        suggestions.append({
            "type": "study",
            "title": "Study Routine",
            "icon": "fa-book",
            "text": "No study hours logged this week. Dedicate 25 minutes of focus today (1 Pomodoro block) to jumpstart your learning.",
            "color": "purple"
        })

    # 5. Habit Completion rates
    habits = Habit.query.filter_by(user_id=user_id).all()
    if habits:
        habit_ids = [h.id for h in habits]
        total_logs = HabitLog.query.filter(
            HabitLog.habit_id.in_(habit_ids),
            HabitLog.date >= seven_days_ago
        ).count()
        
        completed_logs = HabitLog.query.filter(
            HabitLog.habit_id.in_(habit_ids),
            HabitLog.date >= seven_days_ago,
            HabitLog.completed == True
        ).count()
        
        if total_logs > 0:
            comp_rate = completed_logs / total_logs
            if comp_rate < 0.5:
                suggestions.append({
                    "type": "habit",
                    "title": "Habit Consistency",
                    "icon": "fa-calendar-days",
                    "text": f"Your habit completion rate is {comp_rate*100:.0f}% this week. Focus on completing just your top 3 habits tomorrow.",
                    "color": "amber"
                })
            else:
                suggestions.append({
                    "type": "habit",
                    "title": "Habit Streak Master",
                    "icon": "fa-fire",
                    "text": f"Fantastic consistency! You finished {comp_rate*100:.0f}% of your habits. You're building life-changing routines.",
                    "color": "emerald"
                })
                
    # Fallback to general advice if suggestions are low
    if len(suggestions) < 3:
        suggestions.append({
            "type": "general",
            "title": "Welcome to LifeOS",
            "icon": "fa-compass",
            "text": "Create a daily schedule, check off habits, and log study sessions to see dynamic productivity advice here.",
            "color": "blue"
        })
        
    return suggestions
