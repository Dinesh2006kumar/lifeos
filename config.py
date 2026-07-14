import os

class Config:
    # Use environment variable in production (set this in Render dashboard)
    # Falls back to a default only for local development
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'lifeos-dev-key-change-in-production'

    # Database path: on Render use /data (persistent disk), locally use project folder
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    _data_dir = '/data' if os.path.exists('/data') else BASE_DIR
    SQLALCHEMY_DATABASE_URI = (
        os.environ.get('DATABASE_URL') or
        f'sqlite:///{os.path.join(_data_dir, "database.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Upload Folder - also stored on persistent disk when on Render
    UPLOAD_FOLDER = os.path.join(_data_dir, 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB upload limit


