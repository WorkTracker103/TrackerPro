import os
import json
import logging
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, session, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash, check_password_hash
import csv
import glob
import shutil

logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure the database with fallback to SQLite
database_url = os.environ.get("DATABASE_URL", "sqlite:///tracker.db")

# Use SQLite as fallback if DATABASE_URL is not accessible
app.config["SQLALCHEMY_DATABASE_URI"] = database_url

# Only set pool options for PostgreSQL
if database_url and database_url.startswith("postgresql"):
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
else:
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {}

# Initialize the app with the extension
db.init_app(app)

# Ensure directories exist
os.makedirs('data', exist_ok=True)
os.makedirs('screenshots', exist_ok=True)
os.makedirs('templates', exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('daily_reports', exist_ok=True)

# Register mobile API blueprint
from mobile_api import mobile_api
app.register_blueprint(mobile_api)

def load_users():
    """Load users from users.json"""
    try:
        with open('users.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_users(users):
    """Save users to users.json"""
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=2)

def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # Default configuration
        config = {
            "break_time_minutes": 30,
            "auto_sleep_minutes": 10,
            "screenshot_interval_minutes": 5,
            "company_name": "Your Company",
            "license_type": "perpetual",
            "max_employees": 50
        }
        save_config(config)
        return config

def save_config(config):
    """Save configuration to config.json"""
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=2)

def get_employee_data(employee_id):
    """Get employee data from JSON file"""
    try:
        with open(f'data/report_{employee_id}.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"entries": [], "total_work_time": 0, "total_break_time": 0}

def save_employee_data(employee_id, data):
    """Save employee data to JSON file"""
    with open(f'data/report_{employee_id}.json', 'w') as f:
        json.dump(data, f, indent=2)

def calculate_employee_score(entries):
    """Calculate employee productivity score"""
    if not entries:
        return 0
    
    active_blocks = len([e for e in entries if e.get('activity') == 'active'])
    work_done_score = sum(e.get('work_done_score', 0) for e in entries)
    distraction_penalty = sum(e.get('distraction_flags', 0) for e in entries)
    
    base_score = active_blocks * 5 + work_done_score
    final_score = max(0, min(100, base_score - distraction_penalty))
    
    return final_score

@app.route('/')
def index():
    if not session.get('logged_in'):
        return redirect('/login')
    return redirect('/dashboard')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        users = load_users()
        if username in users and check_password_hash(users[username]['password_hash'], password):
            session['logged_in'] = True
            session['username'] = username
            session['user_type'] = users[username].get('user_type', 'founder')
            return redirect('/dashboard')
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect('/login')
    
    # Get today's data
    today = datetime.now().strftime('%Y-%m-%d')
    
    # If employee, show only their data
    if session.get('user_type') == 'employee':
        employee_id = session.get('employee_id', 'EN1')
        data = get_employee_data(employee_id)
        score = calculate_employee_score(data.get('entries', []))
        return render_template('dashboard.html', 
                             employee_data={employee_id: {'score': score, 'entries': data.get('entries', [])}},
                             single_employee=True)
    
    # For founders, show all employees with names
    users = load_users()
    files = [f for f in os.listdir('data') if f.startswith('report_EN') and f.endswith('.json')]
    employee_data = {}
    
    for file in files:
        employee_id = file.replace('report_', '').replace('.json', '')
        data = get_employee_data(employee_id)
        score = calculate_employee_score(data.get('entries', []))
        
        # Get employee name from users.json
        employee_name = users.get(employee_id, {}).get('employee_name', f'Employee {employee_id}')
        department = users.get(employee_id, {}).get('department', 'Unknown')
        
        employee_data[employee_id] = {
            'score': score,
            'entries': data.get('entries', []),
            'total_work_time': data.get('total_work_time', 0),
            'total_break_time': data.get('total_break_time', 0),
            'employee_name': employee_name,
            'department': department,
            'display_name': f"{employee_name} ({employee_id})"
        }
    
    return render_template('dashboard.html', employee_data=employee_data)

@app.route('/compare')
def compare():
    if not session.get('logged_in'):
        return redirect('/login')
    
    files = [f for f in os.listdir('data') if f.startswith('report_EN') and f.endswith('.json')]
    employee_data = {}
    
    for file in files:
        employee_id = file.replace('report_', '').replace('.json', '')
        data = get_employee_data(employee_id)
        score = calculate_employee_score(data.get('entries', []))
        employee_data[employee_id] = {
            'score': score,
            'entries': data.get('entries', [])
        }
    
    # Sort by score for ranking
    sorted_employees = sorted(employee_data.items(), key=lambda x: x[1]['score'], reverse=True)
    
    return render_template('comparison.html', employee_data=dict(sorted_employees))

@app.route('/admin')
def admin_panel():
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    config = load_config()
    users = load_users()
    
    # Get employee list
    employees = [k for k, v in users.items() if v.get('user_type') == 'employee']
    
    return render_template('admin_panel.html', config=config, employees=employees, users=users)

@app.route('/admin/update_config', methods=['POST'])
def update_config():
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    config = load_config()
    config['break_time_minutes'] = int(request.form['break_time_minutes'])
    config['auto_sleep_minutes'] = int(request.form['auto_sleep_minutes'])
    config['screenshot_interval_minutes'] = int(request.form['screenshot_interval_minutes'])
    config['company_name'] = request.form.get('company_name', config.get('company_name', 'Your Company'))
    
    save_config(config)
    return redirect('/admin')

@app.route('/admin/add_employee', methods=['POST'])
def add_employee():
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    employee_id = request.form['employee_id']
    password = request.form['password']
    
    users = load_users()
    users[employee_id] = {
        'password_hash': generate_password_hash(password),
        'user_type': 'employee',
        'employee_id': employee_id,
        'created_date': datetime.now().isoformat()
    }
    save_users(users)
    
    # Initialize employee data file
    initial_data = {"entries": [], "total_work_time": 0, "total_break_time": 0}
    save_employee_data(employee_id, initial_data)
    
    return redirect('/admin')

@app.route('/admin/reset_employee', methods=['POST'])
def reset_employee():
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    employee_id = request.form['employee_id']
    
    # Reset employee data
    initial_data = {"entries": [], "total_work_time": 0, "total_break_time": 0}
    save_employee_data(employee_id, initial_data)
    
    return redirect('/admin')

@app.route('/admin/remove_employee', methods=['POST'])
def remove_employee():
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    employee_id = request.form['employee_id']
    
    # Remove from users
    users = load_users()
    if employee_id in users:
        del users[employee_id]
        save_users(users)
    
    # Remove data file
    try:
        os.remove(f'data/report_{employee_id}.json')
    except FileNotFoundError:
        pass
    
    return redirect('/admin')

@app.route('/export_csv/<employee_id>')
def export_csv(employee_id):
    if not session.get('logged_in'):
        return redirect('/login')
    
    data = get_employee_data(employee_id)
    entries = data.get('entries', [])
    
    # Create CSV file
    csv_filename = f'data/report_{employee_id}.csv'
    with open(csv_filename, 'w', newline='') as csvfile:
        fieldnames = ['time_block', 'activity', 'work_done_score', 'distraction_flags', 'tab_title', 'application']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for entry in entries:
            writer.writerow({
                'time_block': entry.get('time_block', ''),
                'activity': entry.get('activity', ''),
                'work_done_score': entry.get('work_done_score', 0),
                'distraction_flags': entry.get('distraction_flags', 0),
                'tab_title': entry.get('tab_title', ''),
                'application': entry.get('application', '')
            })
    
    return send_file(csv_filename, as_attachment=True)

@app.route('/api/track_activity', methods=['POST'])
def track_activity_api():
    """API endpoint for activity tracking"""
    data = request.json
    employee_id = data.get('employee_id', 'EN1')
    
    # Get existing data
    employee_data = get_employee_data(employee_id)
    
    # Add new entry
    new_entry = {
        'timestamp': datetime.now().isoformat(),
        'time_block': data.get('time_block', ''),
        'activity': data.get('activity', 'unknown'),
        'work_done_score': data.get('work_done_score', 0),
        'distraction_flags': data.get('distraction_flags', 0),
        'tab_title': data.get('tab_title', ''),
        'application': data.get('application', ''),
        'screenshot_path': data.get('screenshot_path', '')
    }
    
    employee_data['entries'].append(new_entry)
    
    # Update totals
    if data.get('activity') == 'active':
        employee_data['total_work_time'] += 1
    elif data.get('activity') == 'break':
        employee_data['total_break_time'] += 1
    
    save_employee_data(employee_id, employee_data)
    
    return jsonify({'status': 'success', 'score': calculate_employee_score(employee_data['entries'])})

@app.route('/admin/cleanup_data', methods=['POST'])
def manual_cleanup():
    """Manual data cleanup trigger"""
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    try:
        from data_cleanup import cleanup_old_data
        cleanup_old_data()
        return jsonify({'success': True, 'message': 'Data cleanup completed successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Cleanup failed: {str(e)}'})

@app.route('/admin/send_reports', methods=['POST'])
def manual_send_reports():
    """Manual email report sending"""
    if not session.get('logged_in') or session.get('user_type') != 'founder':
        return redirect('/login')
    
    try:
        from email_reports import send_daily_reports
        send_daily_reports()
        return jsonify({'success': True, 'message': 'Daily reports sent successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'Email sending failed: {str(e)}'})

@app.route('/daily_reports')
def view_daily_reports():
    """View daily reports summary"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    from data_cleanup import get_daily_reports_summary
    reports = get_daily_reports_summary()
    
    return render_template('daily_reports.html', reports=reports)

@app.route('/mobile_info')
def mobile_info():
    """Show mobile access information"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    config = load_config()
    base_url = request.host_url.rstrip('/')
    
    mobile_endpoints = {
        'login': f'{base_url}/api/mobile/login',
        'daily_report': f'{base_url}/api/mobile/daily_report/[employee_id]',
        'weekly_summary': f'{base_url}/api/mobile/weekly_summary/[employee_id]',
        'leaderboard': f'{base_url}/api/mobile/company_leaderboard',
        'health': f'{base_url}/api/mobile/health'
    }
    
    return render_template('mobile_info.html', endpoints=mobile_endpoints, config=config)

def init_database():
    """Initialize database tables and default data"""
    try:
        with app.app_context():
            # Import models to ensure tables are created
            import models
            db.create_all()
            
            # Initialize default founder account if not exists
            users = load_users()
            if not users:
                users['founder'] = {
                    'password_hash': generate_password_hash('admin123'),
                    'user_type': 'founder',
                    'created_date': datetime.now().isoformat()
                }
                save_users(users)
            logging.info("Database initialized successfully using: %s", 
                        'PostgreSQL' if app.config["SQLALCHEMY_DATABASE_URI"].startswith('postgresql') 
                        else 'SQLite')
    except Exception as e:
        logging.warning(f"Database initialization skipped: {e}")
        logging.info("App will run with JSON file storage only")
        # Initialize default founder account for file-based storage
        users = load_users()
        if not users:
            users['founder'] = {
                'password_hash': generate_password_hash('admin123'),
                'user_type': 'founder',
                'created_date': datetime.now().isoformat()
            }
            save_users(users)
            logging.info("Created default founder account in users.json")

# Try to initialize database, but don't fail if it doesn't work
init_database()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
