from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Gamification
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    
    # Customization & Settings
    theme_color = db.Column(db.String(20), default='blue')  # e.g., 'blue', 'emerald', 'purple', 'amber', 'rose'
    dark_mode = db.Column(db.Boolean, default=True)
    profile_pic = db.Column(db.String(120), default='default_avatar.png')
    
    # Notification preferences
    reminders_enabled = db.Column(db.Boolean, default=True)
    browser_notifications = db.Column(db.Boolean, default=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships will be established in respective models or mapped implicitly
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'
