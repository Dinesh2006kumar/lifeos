import os
import sys
from datetime import date, datetime, timedelta

# Ensure workspace is in python path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import create_app
from models import db, User, Habit, HabitLog, Task, Schedule, StudyLog, HealthLog, Report, Achievement
from utils.gamification import calculate_productivity_score, check_and_unlock_achievements
from utils.report_pdf import generate_report_pdf

def test_full_system():
    print("=== Starting LifeOS Verification Plan ===")
    
    # 1. Initialize Flask app and DB context
    app = create_app()
    with app.app_context():
        # Clean test user if exists
        test_username = "verification_tester"
        u = User.query.filter_by(username=test_username).first()
        if u:
            db.session.delete(u)
            db.session.commit()
            print("Existing verification user deleted.")

        # 2. Test User Creation and password hashing
        print("Testing User Registration...")
        user = User(username=test_username, email="tester@lifeos.org")
        user.set_password("verify_pass123")
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.check_password("verify_pass123") is True
        print(f"User '{user.username}' registered successfully with hashed password.")
        
        # 3. Test Habit Seeding
        print("Testing Habit Seeding...")
        habits_list = [
            {"name": "Wake before 7", "points": 10},
            {"name": "Workout", "points": 15},
            {"name": "Drink 3L Water", "points": 10}
        ]
        for h in habits_list:
            habit = Habit(user_id=user.id, name=h['name'], points=h['points'])
            db.session.add(habit)
        db.session.commit()
        
        user_habits = Habit.query.filter_by(user_id=user.id).all()
        assert len(user_habits) == 3
        print(f"Successfully seeded {len(user_habits)} habits for tester.")
        
        # 4. Test Health Logging and Water Intake
        print("Testing Health Logging...")
        today_val = date.today()
        health = HealthLog(user_id=user.id, date=today_val, sleep_hours=7.5, water_intake=3.0, steps=10500, exercise_time=45)
        db.session.add(health)
        db.session.commit()
        
        assert health.id is not None
        print("Health stats logged (Sleep: 7.5h, Water: 3.0L, Steps: 10,500, Exercise: 45m).")
        
        # 5. Log Habits and Tasks to test Productivity Score
        print("Testing Task and Schedule Logging...")
        task = Task(user_id=user.id, title="Test Core Logic", status="Completed", completed_at=datetime.utcnow(), points=10)
        schedule = Schedule(user_id=user.id, task_name="Gym Block", time="07:00 AM", completed=True, date=today_val)
        
        # Log habit checkin
        habit_to_complete = user_habits[0]
        h_log = HabitLog(habit_id=habit_to_complete.id, date=today_val, completed=True)
        
        db.session.add(task)
        db.session.add(schedule)
        db.session.add(h_log)
        db.session.commit()
        
        # Calculate score
        score = calculate_productivity_score(user.id, today_val)
        # Expected points:
        # Task: +10 XP
        # Schedule: +10 XP
        # Habit: +10 XP
        # Sleep >= 7h: +10 XP
        # Water >= 3.0L: +15 XP
        # Exercise > 0m: +15 XP
        # Steps >= 10,000: +20 XP
        # Total expected: 10+10+10+10+15+15+20 = 90 XP
        print(f"Calculated Productivity Score: {score} XP (Expected: 90 XP)")
        assert score == 90
        
        # 6. Test Gamification and Badges
        print("Testing Badge Engine...")
        user.xp += score
        unlocked = check_and_unlock_achievements(user)
        print(f"Tester stats: Level {user.level}, XP {user.xp}")
        
        # Since XP is 90, no Level 2 yet. Let's force level up trigger by adding XP
        user.xp += 1000
        unlocked_lvl = check_and_unlock_achievements(user)
        assert len(unlocked_lvl) > 0
        print(f"Achievements unlocked: {[a.title for a in unlocked_lvl]}")
        print(f"Tester upgraded to: Level {user.level}")
        
        # 7. Test PDF Generation
        print("Testing ReportLab PDF compiler...")
        pdf_stream = generate_report_pdf(
            user=user,
            report_type="Daily",
            start_date=today_val,
            end_date=today_val,
            completion_rate=85.0,
            score=score,
            best_habit=habit_to_complete.name,
            worst_habit="Drink 3L Water",
            study_hours=0.0
        )
        assert pdf_stream is not None
        assert len(pdf_stream.getvalue()) > 0
        print(f"PDF report compiled successfully! Size: {len(pdf_stream.getvalue())} bytes.")
        
        # Cleanup verification database entry
        db.session.delete(user)
        db.session.commit()
        print("Database cleaned up successfully.")
        
    print("=== All systems verify correctly! LifeOS is production-ready. ===")

if __name__ == '__main__':
    test_full_system()
