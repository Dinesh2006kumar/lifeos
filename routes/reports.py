from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Report, Task, Schedule, Habit, HabitLog, StudyLog
from utils.report_pdf import generate_report_pdf
from utils.gamification import calculate_productivity_score

reports_bp = Blueprint('reports', __name__)

def compile_report_data(user_id, start_date, end_date):
    """
    Gather statistics for the given date range.
    """
    # 1. Total and completed schedules
    schedules = Schedule.query.filter(
        Schedule.user_id == user_id,
        Schedule.date >= start_date,
        Schedule.date <= end_date
    ).all()
    total_scheds = len(schedules)
    completed_scheds = sum(1 for s in schedules if s.completed)
    
    # 2. Total and completed tasks
    tasks = Task.query.filter(
        Task.user_id == user_id,
        Task.due_date >= start_date,
        Task.due_date <= end_date
    ).all()
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t.status == 'Completed')
    
    # 3. Habits performance
    habits = Habit.query.filter_by(user_id=user_id).all()
    total_habits_days = len(habits) * ((end_date - start_date).days + 1)
    
    completed_habits_count = HabitLog.query.join(Habit).filter(
        Habit.user_id == user_id,
        HabitLog.date >= start_date,
        HabitLog.date <= end_date,
        HabitLog.completed == True
    ).count()
    
    # Completion Rate
    total_planned = total_scheds + total_tasks + total_habits_days
    total_completed = completed_scheds + completed_tasks + completed_habits_count
    completion_rate = (total_completed / total_planned * 100) if total_planned > 0 else 0.0
    
    # 4. Total Score (XP earned in this period)
    total_score = 0
    curr_date = start_date
    while curr_date <= end_date:
        total_score += calculate_productivity_score(user_id, curr_date)
        curr_date += timedelta(days=1)
        
    # 5. Best & Worst Habits
    # Count completions per habit in this period
    habit_completions = db.session.query(
        Habit.name, func.count(HabitLog.id).label('completed_count')
    ).join(HabitLog).filter(
        Habit.user_id == user_id,
        HabitLog.date >= start_date,
        HabitLog.date <= end_date,
        HabitLog.completed == True
    ).group_by(Habit.name).order_by(func.count(HabitLog.id).desc()).all()
    
    best_habit = habit_completions[0][0] if habit_completions else "None"
    
    # For worst habit, find any habit that has low completion counts
    # List all habits
    all_habit_names = [h.name for h in habits]
    completed_names_map = {hc[0]: hc[1] for hc in habit_completions}
    
    worst_habit = "None"
    worst_count = 999999
    
    for hn in all_habit_names:
        count = completed_names_map.get(hn, 0)
        if count < worst_count:
            worst_count = count
            worst_habit = hn
            
    if worst_habit == "None" and all_habit_names:
        worst_habit = all_habit_names[0]
        
    # 6. Total study hours
    study_hours = db.session.query(func.sum(StudyLog.hours)).filter(
        StudyLog.user_id == user_id,
        StudyLog.date >= start_date,
        StudyLog.date <= end_date,
        StudyLog.completed == True
    ).scalar() or 0.0
    
    return {
        'completion_rate': round(completion_rate, 1),
        'score': total_score,
        'best_habit': best_habit,
        'worst_habit': worst_habit,
        'study_hours': round(study_hours, 1)
    }

@reports_bp.route('/')
@login_required
def index():
    reports = Report.query.filter_by(user_id=current_user.id).order_by(Report.generated_at.desc()).all()
    return render_template('reports.html', reports=reports)

@reports_bp.route('/generate', methods=['POST'])
@login_required
def generate():
    report_type = request.form.get('report_type', 'Daily')
    user_id = current_user.id
    today_dt = date.today()
    
    if report_type == 'Daily':
        start_date = today_dt
        end_date = today_dt
    elif report_type == 'Weekly':
        start_date = today_dt - timedelta(days=6)
        end_date = today_dt
    elif report_type == 'Monthly':
        start_date = today_dt - timedelta(days=29)
        end_date = today_dt
    else:
        flash('Invalid report type.', 'danger')
        return redirect(url_for('reports.index'))
        
    # Compile statistics
    metrics = compile_report_data(user_id, start_date, end_date)
    
    # Save Report
    new_report = Report(
        user_id=user_id,
        type=report_type,
        start_date=start_date,
        end_date=end_date,
        completion_rate=metrics['completion_rate'],
        score=metrics['score'],
        best_habit=metrics['best_habit'],
        worst_habit=metrics['worst_habit'],
        study_hours=metrics['study_hours']
    )
    
    db.session.add(new_report)
    db.session.commit()
    flash(f'{report_type} report generated successfully!', 'success')
    return redirect(url_for('reports.index'))

@reports_bp.route('/download/<int:report_id>')
@login_required
def download(report_id):
    report = Report.query.get_or_404(report_id)
    if report.user_id != current_user.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('reports.index'))
        
    pdf_buffer = generate_report_pdf(
        user=current_user,
        report_type=report.type,
        start_date=report.start_date,
        end_date=report.end_date,
        completion_rate=report.completion_rate,
        score=report.score,
        best_habit=report.best_habit,
        worst_habit=report.worst_habit,
        study_hours=report.study_hours
    )
    
    filename = f"LifeOS_Report_{report.type}_{report.start_date.strftime('%Y%m%d')}.pdf"
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )
