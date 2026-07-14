import os
from flask import Flask, redirect, url_for
from flask_login import LoginManager
from models import db, User
from config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.schedule import schedule_bp
    from routes.habit import habit_bp
    from routes.goal import goal_bp
    from routes.study import study_bp
    from routes.health import health_bp
    from routes.journal import journal_bp
    from routes.calendar import calendar_bp
    from routes.reports import reports_bp
    from routes.settings import settings_bp
    from routes.api import api_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(schedule_bp, url_prefix='/schedule')
    app.register_blueprint(habit_bp, url_prefix='/habit')
    app.register_blueprint(goal_bp, url_prefix='/goal')
    app.register_blueprint(study_bp, url_prefix='/study')
    app.register_blueprint(health_bp, url_prefix='/health')
    app.register_blueprint(journal_bp, url_prefix='/journal')
    app.register_blueprint(calendar_bp, url_prefix='/calendar')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(settings_bp, url_prefix='/settings')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Global context processor to share theme preferences and user stats easily in layout
    @app.context_processor
    def inject_user_preferences():
        from flask_login import current_user
        if current_user.is_authenticated:
            return {
                'theme_color': current_user.theme_color,
                'dark_mode': current_user.dark_mode,
                'user_xp': current_user.xp,
                'user_level': current_user.level
            }
        return {
            'theme_color': 'blue',
            'dark_mode': True,
            'user_xp': 0,
            'user_level': 1
        }

    # Ensure upload directory exists
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        try:
            os.makedirs(app.config['UPLOAD_FOLDER'])
        except Exception:
            pass

    # Create tables automatically inside application context
    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == '__main__':
    # In production (Render), DEBUG=False and PORT is set by the platform
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)

