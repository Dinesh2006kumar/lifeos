from datetime import datetime, date
from models import db

class StudyLog(db.Model):
    __tablename__ = 'study_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    topic = db.Column(db.String(100), nullable=False)  # e.g., "Python", "Java", "SQL", "AI"
    hours = db.Column(db.Float, default=0.0)
    notes = db.Column(db.Text, nullable=True)
    date = db.Column(db.Date, default=date.today)
    completed = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('study_logs', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<StudyLog {self.topic} - {self.hours}h>'
