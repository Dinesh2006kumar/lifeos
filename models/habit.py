from datetime import datetime, date
from models import db

class Habit(db.Model):
    __tablename__ = 'habits'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    name = db.Column(db.String(100), nullable=False)
    points = db.Column(db.Integer, default=10)
    streak = db.Column(db.Integer, default=0)
    max_streak = db.Column(db.Integer, default=0)
    last_completed = db.Column(db.Date, nullable=True)
    is_custom = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship('User', backref=db.backref('habits', lazy=True, cascade='all, delete-orphan'))
    logs = db.relationship('HabitLog', backref='habit', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Habit {self.name}>'


class HabitLog(db.Model):
    __tablename__ = 'habit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    habit_id = db.Column(db.Integer, db.ForeignKey('habits.id', ondelete='CASCADE'), nullable=False)
    
    date = db.Column(db.Date, default=date.today)
    completed = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<HabitLog {self.habit_id} - {self.date} - {self.completed}>'
