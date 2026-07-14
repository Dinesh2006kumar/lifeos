from datetime import datetime, date
from models import db

class HealthLog(db.Model):
    __tablename__ = 'health_logs'
    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='uq_user_health_date'),)
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    date = db.Column(db.Date, default=date.today)
    sleep_hours = db.Column(db.Float, default=0.0)
    water_intake = db.Column(db.Float, default=0.0)    # In Liters, e.g. 2.5
    calories = db.Column(db.Integer, default=0)         # kcal
    weight = db.Column(db.Float, default=0.0)           # kg
    exercise_time = db.Column(db.Integer, default=0)    # minutes
    steps = db.Column(db.Integer, default=0)
    mood = db.Column(db.String(20), default='Neutral')  # e.g., 'Excellent', 'Good', 'Neutral', 'Bad', 'Awful'
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('health_logs', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<HealthLog {self.date} - Mood: {self.mood}>'
