from datetime import datetime
from models import db

class Achievement(db.Model):
    __tablename__ = 'achievements'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    icon = db.Column(db.String(100), default='fa-medal')   # FontAwesome icon class e.g., 'fa-fire'
    xp_reward = db.Column(db.Integer, default=100)
    
    unlocked_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('achievements', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<Achievement {self.title}>'
