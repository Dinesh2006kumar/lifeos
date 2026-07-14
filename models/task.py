from datetime import datetime, date
from models import db

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    title = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(20), default='Pending')    # "Pending", "Completed"
    due_date = db.Column(db.Date, default=date.today)
    points = db.Column(db.Integer, default=10)
    priority = db.Column(db.String(20), default='Medium')   # "High", "Medium", "Low"
    category = db.Column(db.String(50), default='General')  # e.g., "Work", "Personal", "Health", "Study"
    
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('tasks', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<Task {self.title} - {self.status}>'
