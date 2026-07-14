# LifeOS - Personal Productivity & Habit Tracker

LifeOS is a full-stack personal productivity tracking web application featuring a modern Glassmorphism Dark theme. The application helps users plan, track, analyze, and gamify their daily schedule, habits, goals, studies, health, and journal entries.

## Tech Stack
- **Backend**: Python Flask with modular Blueprints (MVC architecture)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3 (Custom variables, glassmorphic styling), JavaScript
- **Graphics/Charts**: Chart.js
- **Icons**: Font Awesome 6.4.0
- **Reports**: Programmatic PDF generator using ReportLab

## Main Features

1. **Authentication**: Secure password hashing, remember me login, registration, and customize profile themes/colors.
2. **Dashboard**: Daily checklist, progress rings, live clock, mock weather widgets, motivational quotes, and Pomodoro timer.
3. **Daily Schedule**: Block out time for tasks with category, priority, and reminder preferences.
4. **Habit Tracker**: Check off daily habits, reward XP points, and track streak consistency.
5. **Goal Manager**: Daily, weekly, monthly, and yearly goals with progress sliders.
6. **Study Logs**: Log study sessions (Python, Java, AI, ML, SQL, Projects) to track total hours.
7. **Health Tracker**: Log sleep time, water intake (with quick logger), steps, calorie counts, weights, exercise times, and moods. Includes trend charts.
8. **Daily Journal**: Record reflections, gratitudes, wins, mistakes, and tomorrow's core plans.
9. **Interactive Calendar**: Grid selection showing completed tasks, habits, study notes, and journal entries for any historical date.
10. **Reports**: PDF export containing completion percentages, scores, best/worst habits, and charts.
11. **AI Suggestions**: Contextual productivity advice based on 7-day logs (e.g. sleep duration, water intake, study gaps).
12. **Gamification System**: Gain XP by logging tasks and habits. Level up dynamically and unlock medals (Badges).

## Project Structure
```
LifeOS/
├── app.py                  # App factory and DB creator
├── config.py               # Settings and upload folders
├── requirements.txt        # Python libraries
├── database.db             # Local SQLite database (generated on startup)
├── models/                 # SQLAlchemy Database Models
│   ├── __init__.py         # Exposes all models
│   ├── user.py
│   ├── schedule.py
│   ├── habit.py
│   ├── goal.py
│   ├── study.py
│   ├── health.py
│   ├── journal.py
│   ├── task.py
│   ├── report.py
│   └── achievement.py
├── routes/                 # Flask Blueprints (Controllers)
│   ├── __init__.py
│   ├── auth.py             # Login, register, profile picture
│   ├── dashboard.py        # Dashboard stats
│   ├── schedule.py         # Daily schedule CRUD
│   ├── habit.py            # Habits checklist & streaks
│   ├── goal.py             # Goals progress sliders
│   ├── study.py            # Study logging
│   ├── health.py           # Health tracker
│   ├── journal.py          # Reflector notes
│   ├── calendar.py         # Interactive grid details
│   ├── reports.py          # Compile stats and request PDFs
│   ├── settings.py         # Preferences (themes, passwords)
│   └── api.py              # Quick toggles, quotes, weather, AI
├── static/                 # CSS, JavaScript and uploads
│   ├── css/
│   │   ├── style.css       # Layout grids & glassmorphism
│   │   └── theme.css       # Theme accents
│   ├── js/
│   │   ├── app.js          # Sidebar drawer, clocks, widget checks
│   │   ├── charts.js       # Chart.js visualizations
│   │   ├── pomodoro.js     # Pomodoro Focus sessions
│   │   └── notifications.js# System alert reminders
│   └── uploads/            # Profile avatars
├── utils/                  # Backend Business Logic
│   ├── __init__.py
│   ├── gamification.py     # Level up calculations & badges
│   ├── ai_suggestions.py   # Advice rules
│   └── report_pdf.py       # ReportLab PDF creation
└── database/
    ├── __init__.py
    └── init_db.py          # Schema initializer
```

## Setup and Running

1. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Application**:
   ```bash
   python app.py
   ```
   The application will automatically initialize the database `database.db` and open a development server at `http://localhost:5000`.

3. **Register an Account**:
   Creating an account seeds the 14 default habits (e.g. Wake before 7, Workout, DSA, Read Book) to your tracker dashboard immediately.
