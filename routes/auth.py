import os
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, User, Habit

auth_bp = Blueprint('auth', __name__)

DEFAULT_HABITS = [
    {"name": "Wake before 7", "points": 10},
    {"name": "Workout", "points": 15},
    {"name": "Drink 3L Water", "points": 10},
    {"name": "Meditation", "points": 10},
    {"name": "Python", "points": 20},
    {"name": "Java", "points": 20},
    {"name": "DSA", "points": 20},
    {"name": "SQL", "points": 15},
    {"name": "Power BI", "points": 15},
    {"name": "Project Work", "points": 20},
    {"name": "Read Book", "points": 10},
    {"name": "No Social Media", "points": 15},
    {"name": "No Junk Food", "points": 15},
    {"name": "Sleep Before 11", "points": 10}
]

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')
            
        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')
            
        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            flash('Username or Email already registered.', 'danger')
            return render_template('register.html')
            
        # Create User
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.flush()  # to get new_user.id for seeding habits
        
        # Seed default habits
        for habit_data in DEFAULT_HABITS:
            default_habit = Habit(
                user_id=new_user.id,
                name=habit_data['name'],
                points=habit_data['points'],
                is_custom=False
            )
            db.session.add(default_habit)
            
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')
        remember = True if request.form.get('remember') else False
        
        user = User.query.filter((User.username == username_or_email) | (User.email == username_or_email.lower())).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Invalid username/email or password.', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        theme_color = request.form.get('theme_color', 'blue')
        dark_mode = True if request.form.get('dark_mode') else False
        
        # Check if email is taken
        if email != current_user.email:
            existing = User.query.filter_by(email=email).first()
            if existing:
                flash('Email is already in use.', 'danger')
                return render_template('profile.html')
            current_user.email = email
            
        current_user.theme_color = theme_color
        current_user.dark_mode = dark_mode
        
        # Profile avatar upload
        file = request.files.get('profile_pic')
        if file and file.filename != '':
            ext = file.filename.split('.')[-1].lower()
            if ext in ['png', 'jpg', 'jpeg', 'gif']:
                filename = f"user_{current_user.id}.{ext}"
                upload_dir = current_app.config['UPLOAD_FOLDER']
                if not os.path.exists(upload_dir):
                    os.makedirs(upload_dir)
                filepath = os.path.join(upload_dir, filename)
                file.save(filepath)
                current_user.profile_pic = filename
                
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))
        
    return render_template('profile.html')
