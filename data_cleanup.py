"""
Data Cleanup Service for Employee Tracker
Automatically cleans up old data and screenshots after generating daily reports
"""

import os
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
import csv

def load_config():
    """Load configuration"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"data_retention_days": 1, "auto_cleanup_data": True}

def generate_daily_report(employee_id, data):
    """Generate comprehensive daily report for an employee"""
    if not data or not data.get('entries'):
        return None
    
    # Calculate metrics
    total_entries = len(data['entries'])
    active_blocks = len([e for e in data['entries'] if e.get('activity') == 'active'])
    break_blocks = len([e for e in data['entries'] if e.get('activity') == 'break'])
    sleep_blocks = len([e for e in data['entries'] if e.get('activity') == 'sleep'])
    
    total_work_score = sum(e.get('work_done_score', 0) for e in data['entries'])
    total_distractions = sum(e.get('distraction_flags', 0) for e in data['entries'])
    
    # Calculate productivity score
    productivity_score = max(0, min(100, active_blocks * 5 + total_work_score - total_distractions))
    
    # Get employee name from users.json
    try:
        with open('users.json', 'r') as f:
            users = json.load(f)
        employee_name = users.get(employee_id, {}).get('employee_name', f'Employee {employee_id}')
        department = users.get(employee_id, {}).get('department', 'Unknown')
    except:
        employee_name = f'Employee {employee_id}'
        department = 'Unknown'
    
    # Most used applications
    apps = [e.get('application', 'Unknown') for e in data['entries'] if e.get('application')]
    app_counts = {}
    for app in apps:
        app_counts[app] = app_counts.get(app, 0) + 1
    top_apps = sorted(app_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Activity timeline
    timeline = []
    for entry in data['entries']:
        timeline.append({
            'time': entry.get('time_block', 'Unknown'),
            'activity': entry.get('activity', 'unknown'),
            'score': entry.get('work_done_score', 0),
            'app': entry.get('application', 'Unknown')[:30]
        })
    
    # Generate report
    report = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'employee_id': employee_id,
        'employee_name': employee_name,
        'department': department,
        'summary': {
            'productivity_score': productivity_score,
            'total_active_time': active_blocks * 15,  # 15 minutes per block
            'total_break_time': break_blocks * 15,
            'total_idle_time': sleep_blocks * 15,
            'work_score': total_work_score,
            'distractions': total_distractions
        },
        'top_applications': top_apps,
        'timeline': timeline,
        'performance_grade': get_performance_grade(productivity_score),
        'recommendations': get_recommendations(productivity_score, total_distractions, active_blocks)
    }
    
    return report

def get_performance_grade(score):
    """Get performance grade based on score"""
    if score >= 90: return 'Excellent'
    elif score >= 80: return 'Good'
    elif score >= 70: return 'Average'
    elif score >= 60: return 'Below Average'
    else: return 'Needs Improvement'

def get_recommendations(score, distractions, active_blocks):
    """Generate recommendations based on performance"""
    recommendations = []
    
    if score < 70:
        recommendations.append("Focus on increasing active work time")
    
    if distractions > 20:
        recommendations.append("Reduce distracting activities and websites")
    
    if active_blocks < 15:
        recommendations.append("Increase work engagement throughout the day")
    
    if score >= 85:
        recommendations.append("Excellent performance! Keep up the good work")
    
    return recommendations

def save_daily_report(employee_id, report):
    """Save daily report to file"""
    reports_dir = Path('daily_reports')
    reports_dir.mkdir(exist_ok=True)
    
    # Save as JSON
    date_str = datetime.now().strftime('%Y-%m-%d')
    report_file = reports_dir / f"{employee_id}_{date_str}.json"
    
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    # Save as CSV for easy analysis
    csv_file = reports_dir / f"{employee_id}_{date_str}.csv"
    with open(csv_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Employee ID', 'Employee Name', 'Department', 'Date', 
                        'Productivity Score', 'Active Time (min)', 'Break Time (min)',
                        'Work Score', 'Distractions', 'Performance Grade'])
        
        writer.writerow([
            report['employee_id'], report['employee_name'], report['department'],
            report['date'], report['summary']['productivity_score'],
            report['summary']['total_active_time'], report['summary']['total_break_time'],
            report['summary']['work_score'], report['summary']['distractions'],
            report['performance_grade']
        ])
        
        # Timeline data
        writer.writerow([])
        writer.writerow(['Timeline'])
        writer.writerow(['Time', 'Activity', 'Score', 'Application'])
        for entry in report['timeline']:
            writer.writerow([entry['time'], entry['activity'], entry['score'], entry['app']])
    
    print(f"✅ Daily report saved for {report['employee_name']} ({employee_id})")
    return report_file, csv_file

def cleanup_old_data():
    """Clean up old data and screenshots after generating reports"""
    config = load_config()
    
    if not config.get('auto_cleanup_data', True):
        print("⏸️ Auto cleanup is disabled")
        return
    
    retention_days = config.get('data_retention_days', 1)
    cutoff_date = datetime.now() - timedelta(days=retention_days)
    
    print(f"🧹 Starting cleanup of data older than {retention_days} day(s)...")
    
    # Generate daily reports before cleanup
    data_dir = Path('data')
    if data_dir.exists():
        for file_path in data_dir.glob('report_*.json'):
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                
                employee_id = file_path.stem.replace('report_', '')
                
                # Generate daily report
                report = generate_daily_report(employee_id, data)
                if report:
                    save_daily_report(employee_id, report)
                
                # Clean up old data file (keep only current day structure)
                file_date = datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_date < cutoff_date:
                    # Reset the file with empty structure instead of deleting
                    empty_data = {
                        "entries": [],
                        "total_work_time": 0,
                        "total_break_time": 0,
                        "employee_name": data.get('employee_name', f'Employee {employee_id}'),
                        "employee_id": employee_id,
                        "department": data.get('department', 'Unknown'),
                        "last_updated": datetime.now().isoformat()
                    }
                    
                    with open(file_path, 'w') as f:
                        json.dump(empty_data, f, indent=2)
                    
                    print(f"🗃️ Reset data file for {employee_id}")
                    
            except Exception as e:
                print(f"❌ Error processing {file_path}: {e}")
    
    # Cleanup old screenshots
    screenshots_dir = Path('screenshots')
    if screenshots_dir.exists():
        cleaned_count = 0
        for screenshot in screenshots_dir.glob('*.png'):
            try:
                file_date = datetime.fromtimestamp(screenshot.stat().st_mtime)
                if file_date < cutoff_date:
                    screenshot.unlink()
                    cleaned_count += 1
            except Exception as e:
                print(f"❌ Error deleting screenshot {screenshot}: {e}")
        
        print(f"🖼️ Cleaned up {cleaned_count} old screenshots")
    
    # Cleanup old daily reports (keep last 30 days)
    reports_dir = Path('daily_reports')
    if reports_dir.exists():
        report_cutoff = datetime.now() - timedelta(days=30)
        cleaned_reports = 0
        
        for report_file in reports_dir.glob('*.json'):
            try:
                file_date = datetime.fromtimestamp(report_file.stat().st_mtime)
                if file_date < report_cutoff:
                    report_file.unlink()
                    # Also delete corresponding CSV
                    csv_file = report_file.with_suffix('.csv')
                    if csv_file.exists():
                        csv_file.unlink()
                    cleaned_reports += 1
            except Exception as e:
                print(f"❌ Error deleting report {report_file}: {e}")
        
        print(f"📊 Cleaned up {cleaned_reports} old daily reports")
    
    print("✅ Data cleanup completed successfully!")

def get_daily_reports_summary():
    """Get summary of today's reports for all employees"""
    reports_dir = Path('daily_reports')
    if not reports_dir.exists():
        return []
    
    today = datetime.now().strftime('%Y-%m-%d')
    today_reports = []
    
    for report_file in reports_dir.glob(f'*_{today}.json'):
        try:
            with open(report_file, 'r') as f:
                report = json.load(f)
                today_reports.append(report)
        except Exception as e:
            print(f"Error reading report {report_file}: {e}")
    
    # Sort by productivity score
    today_reports.sort(key=lambda x: x['summary']['productivity_score'], reverse=True)
    return today_reports

if __name__ == "__main__":
    cleanup_old_data()