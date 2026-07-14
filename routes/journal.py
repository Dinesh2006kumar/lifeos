from datetime import datetime, date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Journal

journal_bp = Blueprint('journal', __name__)

@journal_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    user_id = current_user.id
    today_dt = date.today()
    
    if request.method == 'POST':
        date_str = request.form.get('date', '').strip()
        notes = request.form.get('notes', '').strip()
        gratitude = request.form.get('gratitude', '').strip()
        wins = request.form.get('wins', '').strip()
        mistakes = request.form.get('mistakes', '').strip()
        tomorrow_plan = request.form.get('tomorrow_plan', '').strip()
        
        try:
            log_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            log_date = today_dt
            
        journal = Journal.query.filter_by(user_id=user_id, date=log_date).first()
        is_new = False
        if not journal:
            journal = Journal(user_id=user_id, date=log_date)
            db.session.add(journal)
            is_new = True
            
        journal.notes = notes
        journal.gratitude = gratitude
        journal.wins = wins
        journal.mistakes = mistakes
        journal.tomorrow_plan = tomorrow_plan
        
        if is_new:
            current_user.xp += 10
            flash('Journal entry saved! +10 XP', 'success')
        else:
            flash('Journal entry updated successfully!', 'success')
            
        db.session.commit()
        return redirect(url_for('journal.index', date=date_str))
        
    # GET request
    selected_date_str = request.args.get('date')
    if selected_date_str:
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        except ValueError:
            selected_date = today_dt
    else:
        selected_date = today_dt
        
    journal = Journal.query.filter_by(user_id=user_id, date=selected_date).first()
    recent_journals = Journal.query.filter_by(user_id=user_id).order_by(Journal.date.desc()).limit(5).all()
    
    return render_template(
        'journal.html',
        journal=journal,
        recent_journals=recent_journals,
        selected_date=selected_date,
        selected_date_str=selected_date.strftime('%Y-%m-%d'),
        today_date_str=today_dt.strftime('%Y-%m-%d')
    )
