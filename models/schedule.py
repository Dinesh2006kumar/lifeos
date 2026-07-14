from datetime import datetime, date
from models import db

class Schedule(db.Model):
    __tablename__ = 'schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    time = db.Column(db.String(20), nullable=False)        # e.g., "07:00 AM"
    task_name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), default='General')  # e.g., "Health", "Study", "Work", "Routine"
    priority = db.Column(db.String(20), default='Medium')   # "High", "Medium", "Low"
    reminder = db.Column(db.Boolean, default=False)
    completed = db.Column(db.Boolean, default=False)
    date = db.Column(db.Date, default=date.today)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('schedules', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<Schedule {self.time} - {self.task_name}>'
