"""
Test Flask app + SQLAlchemy connection
"""
import sys
import os

# Change to backend directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

print("DATABASE_URL from env:", os.environ.get('DATABASE_URL', 'NOT SET'))
print("MYSQL_PASSWORD from env:", os.environ.get('MYSQL_PASSWORD', 'NOT SET'))

# Test SQLAlchemy connection
try:
    from config import get_config
    config = get_config('development')
    print("SQLAlchemy URI:", config.SQLALCHEMY_DATABASE_URI)
    
    from models import db
    from flask import Flask
    app = Flask(__name__)
    app.config.from_object(config)
    db.init_app(app)
    
    with app.app_context():
        result = db.session.execute(db.text("SELECT VERSION()")).fetchone()
        print(f"SUCCESS: Flask+SQLAlchemy connected! MariaDB version: {result[0]}")
        
        # Check tables
        tables = db.session.execute(db.text("SHOW TABLES;")).fetchall()
        print(f"Tables: {[t[0] for t in tables]}")
        db.session.close()

except Exception as e:
    print(f"FAILED: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
