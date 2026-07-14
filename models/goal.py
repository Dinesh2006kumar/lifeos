from datetime import datetime
from models import db

class Goal(db.Model):
    __tablename__ = 'goals'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    deadline = db.Column(db.Date, nullable=False)
    priority = db.Column(db.String(20), default='Medium')  # "High", "Medium", "Low"
    type = db.Column(db.String(20), nullable=False)        # "Daily", "Weekly", "Monthly", "Yearly"
    status = db.Column(db.String(20), default='Pending')    # "Pending", "In Progress", "Completed"
    progress = db.Column(db.Integer, default=0)            # 0 to 100
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('goals', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<Goal {self.title} ({self.type})>'
