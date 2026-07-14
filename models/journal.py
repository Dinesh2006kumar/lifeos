from datetime import datetime, date
from models import db

class Journal(db.Model):
    __tablename__ = 'journals'
    __table_args__ = (db.UniqueConstraint('user_id', 'date', name='uq_user_journal_date'),)
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    
    date = db.Column(db.Date, default=date.today)
    notes = db.Column(db.Text, nullable=True)
    gratitude = db.Column(db.Text, nullable=True)
    wins = db.Column(db.Text, nullable=True)
    mistakes = db.Column(db.Text, nullable=True)
    tomorrow_plan = db.Column(db.Text, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('journals', lazy=True, cascade='all, delete-orphan'))

    def __repr__(self):
        return f'<Journal {self.date}>'
