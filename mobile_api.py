"""
Mobile API endpoints for Employee Tracker
Provides mobile-friendly endpoints for daily reports and employee data
"""

from flask import Blueprint, jsonify, request, session
from datetime import datetime, timedelta
from pathlib import Path
import json
import os

mobile_api = Blueprint('mobile_api', __name__, url_prefix='/api/mobile')

def load_users():
    """Load users from users.json"""
    try:
        with open('users.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def authenticate_mobile_user(employee_id, password):
    """Authenticate mobile user"""
    users = load_users()
    user = users.get(employee_id)
    
    if user:
        from werkzeug.security import check_password_hash
        return check_password_hash(user['password_hash'], password)
    return False

@mobile_api.route('/login', methods=['POST'])
def mobile_login():
    """Mobile login endpoint"""
    data = request.get_json()
    employee_id = data.get('employee_id')
    password = data.get('password')
    
    if not employee_id or not password:
        return jsonify({'error': 'Employee ID and password required'}), 400
    
    if authenticate_mobile_user(employee_id, password):
        users = load_users()
        user = users.get(employee_id, {})
        
        return jsonify({
            'success': True,
            'employee_id': employee_id,
            'employee_name': user.get('employee_name', f'Employee {employee_id}'),
            'department': user.get('department', 'Unknown'),
            'user_type': user.get('user_type', 'employee')
        })
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@mobile_api.route('/daily_report/<employee_id>')
def get_daily_report(employee_id):
    """Get daily report for specific employee"""
    # Simple authentication check
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({'error': 'Authorization required'}), 401
    
    # Get today's report
    today = datetime.now().strftime('%Y-%m-%d')
    reports_dir = Path('daily_reports')
    report_file = reports_dir / f"{employee_id}_{today}.json"
    
    if report_file.exists():
        try:
            with open(report_file, 'r') as f:
                report = json.load(f)
            
            # Format for mobile
            mobile_report = {
                'date': report['date'],
                'employee_name': report['employee_name'],
                'department': report['department'],
                'productivity_score': report['summary']['productivity_score'],
                'performance_grade': report['performance_grade'],
                'active_time_minutes': report['summary']['total_active_time'],
                'break_time_minutes': report['summary']['total_break_time'],
                'work_score': report['summary']['work_score'],
                'distractions': report['summary']['distractions'],
                'top_applications': report['top_applications'][:3],  # Top 3 only for mobile
                'recommendations': report['recommendations'],
                'timeline_summary': {
                    'most_productive_hour': get_most_productive_hour(report['timeline']),
                    'total_activities': len(report['timeline'])
                }
            }
            
            return jsonify(mobile_report)
            
        except Exception as e:
            return jsonify({'error': f'Error loading report: {str(e)}'}), 500
    else:
        # If no report exists, get current data
        try:
            with open(f'data/report_{employee_id}.json', 'r') as f:
                current_data = json.load(f)
            
            # Calculate current metrics
            active_blocks = len([e for e in current_data.get('entries', []) if e.get('activity') == 'active'])
            work_score = sum(e.get('work_done_score', 0) for e in current_data.get('entries', []))
            distractions = sum(e.get('distraction_flags', 0) for e in current_data.get('entries', []))
            productivity_score = max(0, min(100, active_blocks * 5 + work_score - distractions))
            
            users = load_users()
            user = users.get(employee_id, {})
            
            mobile_report = {
                'date': today,
                'employee_name': user.get('employee_name', f'Employee {employee_id}'),
                'department': user.get('department', 'Unknown'),
                'productivity_score': productivity_score,
                'performance_grade': get_performance_grade(productivity_score),
                'active_time_minutes': active_blocks * 15,
                'break_time_minutes': current_data.get('total_break_time', 0),
                'work_score': work_score,
                'distractions': distractions,
                'top_applications': [],
                'recommendations': ['Report being generated...'],
                'timeline_summary': {
                    'most_productive_hour': 'Calculating...',
                    'total_activities': len(current_data.get('entries', []))
                },
                'status': 'live_tracking'
            }
            
            return jsonify(mobile_report)
            
        except Exception as e:
            return jsonify({'error': 'No data available for today'}), 404

def get_performance_grade(score):
    """Get performance grade"""
    if score >= 90: return 'Excellent'
    elif score >= 80: return 'Good'
    elif score >= 70: return 'Average'
    elif score >= 60: return 'Below Average'
    else: return 'Needs Improvement'

def get_most_productive_hour(timeline):
    """Find the most productive hour from timeline"""
    if not timeline:
        return 'No data'
    
    hour_scores = {}
    for entry in timeline:
        time = entry.get('time', '00:00')
        hour = time.split(':')[0]
        score = entry.get('score', 0)
        
        if hour not in hour_scores:
            hour_scores[hour] = []
        hour_scores[hour].append(score)
    
    # Calculate average score per hour
    hour_averages = {}
    for hour, scores in hour_scores.items():
        hour_averages[hour] = sum(scores) / len(scores) if scores else 0
    
    if hour_averages:
        best_hour = max(hour_averages, key=hour_averages.get)
        return f"{best_hour}:00"
    
    return 'No data'

@mobile_api.route('/weekly_summary/<employee_id>')
def get_weekly_summary(employee_id):
    """Get weekly summary for employee"""
    reports_dir = Path('daily_reports')
    if not reports_dir.exists():
        return jsonify({'error': 'No reports available'}), 404
    
    # Get last 7 days of reports
    weekly_data = []
    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        report_file = reports_dir / f"{employee_id}_{date}.json"
        
        if report_file.exists():
            try:
                with open(report_file, 'r') as f:
                    report = json.load(f)
                    weekly_data.append({
                        'date': date,
                        'productivity_score': report['summary']['productivity_score'],
                        'active_time': report['summary']['total_active_time'],
                        'performance_grade': report['performance_grade']
                    })
            except Exception as e:
                continue
    
    if not weekly_data:
        return jsonify({'error': 'No weekly data available'}), 404
    
    # Calculate weekly averages
    avg_productivity = sum(day['productivity_score'] for day in weekly_data) / len(weekly_data)
    avg_active_time = sum(day['active_time'] for day in weekly_data) / len(weekly_data)
    
    weekly_summary = {
        'employee_id': employee_id,
        'week_ending': datetime.now().strftime('%Y-%m-%d'),
        'days_tracked': len(weekly_data),
        'average_productivity': round(avg_productivity, 1),
        'average_active_time': round(avg_active_time, 1),
        'daily_scores': weekly_data,
        'trend': 'improving' if len(weekly_data) > 1 and weekly_data[0]['productivity_score'] > weekly_data[-1]['productivity_score'] else 'stable'
    }
    
    return jsonify(weekly_summary)

@mobile_api.route('/company_leaderboard')
def get_company_leaderboard():
    """Get company-wide leaderboard"""
    reports_dir = Path('daily_reports')
    if not reports_dir.exists():
        return jsonify({'error': 'No reports available'}), 404
    
    today = datetime.now().strftime('%Y-%m-%d')
    leaderboard = []
    
    for report_file in reports_dir.glob(f'*_{today}.json'):
        try:
            with open(report_file, 'r') as f:
                report = json.load(f)
                leaderboard.append({
                    'employee_id': report['employee_id'],
                    'employee_name': report['employee_name'],
                    'department': report['department'],
                    'productivity_score': report['summary']['productivity_score'],
                    'performance_grade': report['performance_grade']
                })
        except Exception as e:
            continue
    
    # Sort by productivity score
    leaderboard.sort(key=lambda x: x['productivity_score'], reverse=True)
    
    # Add ranking
    for i, employee in enumerate(leaderboard):
        employee['rank'] = i + 1
        if i < 3:
            employee['medal'] = ['🥇', '🥈', '🥉'][i]
        else:
            employee['medal'] = None
    
    return jsonify({
        'date': today,
        'total_employees': len(leaderboard),
        'leaderboard': leaderboard[:10]  # Top 10 for mobile
    })

@mobile_api.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })