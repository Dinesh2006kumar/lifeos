from datetime import datetime
from models import db

class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    type = db.Column(db.String(20), nullable=False)        # "Daily", "Weekly", "Monthly"
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    
    completion_rate = db.Column(db.Float, default=0.0)     # percentage of tasks/habits completed (0.0 to 100.0)
    score = db.Column(db.Integer, default=0)                # productivity score
    best_habit = db.Column(db.String(100), nullable=True)
    worst_habit = db.Column(db.String(100), nullable=True)
    study_hours = db.Column(db.Float, default=0.0)
    
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('reports', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<Report {self.type} - {self.start_date}>'
