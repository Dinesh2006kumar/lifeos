from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from models import db, User

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'preferences':
            theme_color = request.form.get('theme_color', 'blue')
            dark_mode = True if request.form.get('dark_mode') else False
            reminders_enabled = True if request.form.get('reminders_enabled') else False
            browser_notifications = True if request.form.get('browser_notifications') else False
            
            current_user.theme_color = theme_color
            current_user.dark_mode = dark_mode
            current_user.reminders_enabled = reminders_enabled
            current_user.browser_notifications = browser_notifications
            
            db.session.commit()
            flash('Preferences updated successfully!', 'success')
            return redirect(url_for('settings.index'))
            
        elif action == 'password':
            old_password = request.form.get('old_password', '')
            new_password = request.form.get('new_password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not old_password or not new_password:
                flash('Please fill in all password fields.', 'danger')
                return redirect(url_for('settings.index'))
                
            if not current_user.check_password(old_password):
                flash('Incorrect current password.', 'danger')
                return redirect(url_for('settings.index'))
                
            if new_password != confirm_password:
                flash('New passwords do not match.', 'danger')
                return redirect(url_for('settings.index'))
                
            current_user.set_password(new_password)
            db.session.commit()
            flash('Password changed successfully!', 'success')
            return redirect(url_for('settings.index'))
            
    return render_template('settings.html')
