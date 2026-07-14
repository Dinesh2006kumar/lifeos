import os
import sys

# Ensure parent directory is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db

def init_db():
    print("Initializing LifeOS Database...")
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database tables initialized successfully.")

if __name__ == '__main__':
    init_db()
