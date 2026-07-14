from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Expose models for easier imports across blueprints
from models.user import User
from models.schedule import Schedule
from models.habit import Habit, HabitLog
from models.goal import Goal
from models.study import StudyLog
from models.health import HealthLog
from models.journal import Journal
from models.task import Task
from models.report import Report
from models.achievement import Achievement

