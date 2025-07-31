from app import db
from datetime import datetime

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(10), unique=True, nullable=False)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    user_type = db.Column(db.String(20), default='employee')
    created_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(10), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    activity_type = db.Column(db.String(20), nullable=False)  # active, break, sleep
    work_done_score = db.Column(db.Integer, default=0)
    distraction_flags = db.Column(db.Integer, default=0)
    tab_title = db.Column(db.String(255))
    application = db.Column(db.String(100))
    screenshot_path = db.Column(db.String(255))

class DailyReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.String(10), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow().date)
    total_work_time = db.Column(db.Integer, default=0)  # in minutes
    total_break_time = db.Column(db.Integer, default=0)  # in minutes
    productivity_score = db.Column(db.Integer, default=0)
    total_distractions = db.Column(db.Integer, default=0)
    
class Configuration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), unique=True, nullable=False)
    value = db.Column(db.String(255), nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
