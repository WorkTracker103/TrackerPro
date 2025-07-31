"""
Email Reporting System for Employee Tracker
Sends daily reports via email to founders and employees
"""

import smtplib
import ssl
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from pathlib import Path
import schedule
import time

def load_config():
    """Load email configuration"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def load_users():
    """Load users data"""
    try:
        with open('users.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def get_email_credentials():
    """Get email credentials from environment or config"""
    return {
        'smtp_server': os.environ.get('SMTP_SERVER', 'smtp.gmail.com'),
        'smtp_port': int(os.environ.get('SMTP_PORT', '587')),
        'email': os.environ.get('COMPANY_EMAIL', 'your-company@example.com'),
        'password': os.environ.get('EMAIL_PASSWORD', ''),
        'app_password': os.environ.get('EMAIL_APP_PASSWORD', '')  # For Gmail app passwords
    }

def create_employee_daily_report_html(report):
    """Create HTML email template for individual employee report"""
    
    # Determine color based on performance
    if report['summary']['productivity_score'] >= 80:
        score_color = '#28a745'  # Green
    elif report['summary']['productivity_score'] >= 60:
        score_color = '#ffc107'  # Yellow
    else:
        score_color = '#dc3545'  # Red
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Daily Productivity Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; }}
            .score-circle {{ width: 80px; height: 80px; border-radius: 50%; background: {score_color}; color: white; display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: bold; margin: 0 auto 20px; }}
            .metric {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 8px; }}
            .metric-title {{ font-weight: bold; color: #495057; }}
            .metric-value {{ font-size: 18px; color: #007bff; }}
            .timeline {{ background: #fff; border: 1px solid #dee2e6; border-radius: 8px; padding: 15px; margin: 20px 0; }}
            .timeline-item {{ padding: 8px 0; border-bottom: 1px solid #f1f3f4; }}
            .timeline-item:last-child {{ border-bottom: none; }}
            .app-list {{ background: #e9ecef; padding: 10px; border-radius: 5px; }}
            .recommendation {{ background: #d1ecf1; border-left: 4px solid #bee5eb; padding: 10px; margin: 5px 0; }}
            .footer {{ background: #f8f9fa; padding: 15px; text-align: center; color: #6c757d; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Daily Productivity Report</h1>
            <p>{report['date']} | {report['employee_name']}</p>
        </div>
        
        <div class="content">
            <div class="score-circle">{report['summary']['productivity_score']}%</div>
            <h2 style="text-align: center; color: {score_color};">{report['performance_grade']}</h2>
            
            <div class="metric">
                <div class="metric-title">🎯 Active Work Time</div>
                <div class="metric-value">{report['summary']['total_active_time']} minutes</div>
            </div>
            
            <div class="metric">
                <div class="metric-title">☕ Break Time</div>
                <div class="metric-value">{report['summary']['total_break_time']} minutes</div>
            </div>
            
            <div class="metric">
                <div class="metric-title">📊 Work Score</div>
                <div class="metric-value">{report['summary']['work_score']}/10</div>
            </div>
            
            <div class="metric">
                <div class="metric-title">⚠️ Distractions</div>
                <div class="metric-value">{report['summary']['distractions']} incidents</div>
            </div>
            
            <h3>📱 Top Applications Used</h3>
            <div class="app-list">
    """
    
    for app, count in report['top_applications'][:5]:
        html += f"<div>{app}: {count} times</div>"
    
    html += f"""
            </div>
            
            <h3>💡 Recommendations</h3>
    """
    
    for rec in report['recommendations']:
        html += f'<div class="recommendation">{rec}</div>'
    
    html += f"""
            <div class="timeline">
                <h4>📅 Activity Timeline (Recent Activities)</h4>
    """
    
    for entry in report['timeline'][-8:]:  # Last 8 activities
        activity_icon = {'active': '🟢', 'break': '🟡', 'sleep': '🔴'}.get(entry['activity'], '⚫')
        html += f"""
                <div class="timeline-item">
                    {activity_icon} {entry['time']} - {entry['app']} (Score: {entry['score']})
                </div>
        """
    
    html += """
            </div>
        </div>
        
        <div class="footer">
            <p>This is an automated report from your Employee Productivity Tracker</p>
            <p>Access your mobile dashboard anytime for real-time updates</p>
        </div>
    </body>
    </html>
    """
    
    return html

def create_founder_summary_html(all_reports, config):
    """Create HTML email template for founder summary"""
    
    total_employees = len(all_reports)
    avg_productivity = sum(r['summary']['productivity_score'] for r in all_reports) / total_employees if total_employees > 0 else 0
    high_performers = len([r for r in all_reports if r['summary']['productivity_score'] >= 80])
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Daily Company Productivity Summary</title>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 800px; margin: 0 auto; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
            .summary-cards {{ display: flex; flex-wrap: wrap; gap: 15px; margin: 20px 0; }}
            .card {{ background: #f8f9fa; padding: 20px; border-radius: 8px; flex: 1; min-width: 200px; text-align: center; }}
            .card-value {{ font-size: 28px; font-weight: bold; color: #007bff; }}
            .employee-row {{ display: flex; align-items: center; padding: 10px; border-bottom: 1px solid #dee2e6; }}
            .employee-row:nth-child(even) {{ background: #f8f9fa; }}
            .employee-name {{ flex: 1; font-weight: bold; }}
            .employee-score {{ width: 80px; text-align: center; padding: 5px 10px; border-radius: 20px; color: white; font-weight: bold; }}
            .score-excellent {{ background: #28a745; }}
            .score-good {{ background: #17a2b8; }}
            .score-average {{ background: #ffc107; color: #333; }}
            .score-poor {{ background: #dc3545; }}
            .department {{ color: #6c757d; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 Daily Company Report</h1>
            <p>{datetime.now().strftime('%Y-%m-%d')} | {config.get('company_name', 'Your Company')}</p>
        </div>
        
        <div class="summary-cards">
            <div class="card">
                <div class="card-value">{total_employees}</div>
                <div>Total Employees</div>
            </div>
            <div class="card">
                <div class="card-value">{avg_productivity:.1f}%</div>
                <div>Average Productivity</div>
            </div>
            <div class="card">
                <div class="card-value">{high_performers}</div>
                <div>High Performers (80%+)</div>
            </div>
            <div class="card">
                <div class="card-value">{total_employees - high_performers}</div>
                <div>Need Attention</div>
            </div>
        </div>
        
        <h2>🏆 Employee Performance Ranking</h2>
        <div style="background: white; border: 1px solid #dee2e6; border-radius: 8px; overflow: hidden;">
    """
    
    # Sort employees by productivity score
    sorted_reports = sorted(all_reports, key=lambda x: x['summary']['productivity_score'], reverse=True)
    
    for i, report in enumerate(sorted_reports):
        score = report['summary']['productivity_score']
        
        # Determine score class
        if score >= 85:
            score_class = 'score-excellent'
        elif score >= 70:
            score_class = 'score-good'
        elif score >= 60:
            score_class = 'score-average'
        else:
            score_class = 'score-poor'
        
        # Add medal for top 3
        medal = ''
        if i == 0:
            medal = '🥇 '
        elif i == 1:
            medal = '🥈 '
        elif i == 2:
            medal = '🥉 '
        
        html += f"""
            <div class="employee-row">
                <div class="employee-name">
                    {medal}{report['employee_name']} ({report['employee_id']})
                    <div class="department">{report['department']}</div>
                </div>
                <div class="employee-score {score_class}">{score}%</div>
            </div>
        """
    
    html += """
        </div>
        
        <div style="background: #e9ecef; padding: 20px; margin: 20px 0; border-radius: 8px;">
            <h3>📈 Key Insights</h3>
            <ul>
    """
    
    # Add insights
    if avg_productivity >= 80:
        html += "<li>✅ Excellent team performance today!</li>"
    elif avg_productivity >= 70:
        html += "<li>✅ Good overall team productivity</li>"
    else:
        html += "<li>⚠️ Team productivity below target - consider team meeting</li>"
    
    if high_performers > total_employees * 0.7:
        html += "<li>🎯 Most employees are performing well</li>"
    else:
        html += "<li>📚 Some employees may need additional support or training</li>"
    
    # Find top performer
    if sorted_reports:
        top_performer = sorted_reports[0]
        html += f"<li>🌟 Top performer: {top_performer['employee_name']} with {top_performer['summary']['productivity_score']}%</li>"
    
    html += """
            </ul>
        </div>
        
        <div style="background: #f8f9fa; padding: 15px; text-align: center; color: #6c757d; font-size: 12px;">
            <p>Employee Productivity Tracker - Automated Daily Report</p>
            <p>Access your admin dashboard for detailed analytics and employee management</p>
        </div>
    </body>
    </html>
    """
    
    return html

def send_email(to_email, subject, html_content, attachments=None):
    """Send email with HTML content"""
    credentials = get_email_credentials()
    
    if not credentials['password'] and not credentials['app_password']:
        print("❌ Email credentials not configured")
        return False
    
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = credentials['email']
        message["To"] = to_email
        
        # Add HTML content
        html_part = MIMEText(html_content, "html")
        message.attach(html_part)
        
        # Add attachments if provided
        if attachments:
            for file_path in attachments:
                if os.path.exists(file_path):
                    with open(file_path, "rb") as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {os.path.basename(file_path)}'
                    )
                    message.attach(part)
        
        # Send email
        context = ssl.create_default_context()
        password = credentials['app_password'] or credentials['password']
        
        with smtplib.SMTP(credentials['smtp_server'], credentials['smtp_port']) as server:
            server.starttls(context=context)
            server.login(credentials['email'], password)
            server.send_message(message)
        
        print(f"✅ Email sent successfully to {to_email}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
        return False

def send_daily_reports():
    """Send daily reports to all employees and founder"""
    print(f"📧 Starting daily email reports at {datetime.now().strftime('%H:%M')}...")
    
    config = load_config()
    users = load_users()
    
    if not config.get('daily_email_reports', True):
        print("📧 Daily email reports are disabled")
        return
    
    # Get today's reports
    reports_dir = Path('daily_reports')
    if not reports_dir.exists():
        print("❌ No daily reports directory found")
        return
    
    today = datetime.now().strftime('%Y-%m-%d')
    all_reports = []
    
    # Load all today's reports
    for report_file in reports_dir.glob(f'*_{today}.json'):
        try:
            with open(report_file, 'r') as f:
                report = json.load(f)
                all_reports.append(report)
        except Exception as e:
            print(f"❌ Error loading report {report_file}: {e}")
    
    if not all_reports:
        print("📧 No reports available for today")
        return
    
    print(f"📊 Found {len(all_reports)} employee reports for today")
    
    # Send individual reports to employees
    employee_emails_sent = 0
    for report in all_reports:
        employee_id = report['employee_id']
        user = users.get(employee_id, {})
        employee_email = user.get('email')
        
        if employee_email:
            subject = f"Your Daily Productivity Report - {report['date']}"
            html_content = create_employee_daily_report_html(report)
            
            # Attach CSV report
            csv_file = reports_dir / f"{employee_id}_{today}.csv"
            attachments = [str(csv_file)] if csv_file.exists() else None
            
            if send_email(employee_email, subject, html_content, attachments):
                employee_emails_sent += 1
    
    print(f"📧 Sent {employee_emails_sent} individual employee reports")
    
    # Send summary report to founder
    founder_email = config.get('founder_email')
    if founder_email and all_reports:
        subject = f"Daily Company Productivity Summary - {today}"
        html_content = create_founder_summary_html(all_reports, config)
        
        if send_email(founder_email, subject, html_content):
            print("📧 Founder summary report sent successfully")
    
    print("✅ Daily email reports completed")

def schedule_daily_reports():
    """Schedule daily reports"""
    config = load_config()
    report_time = config.get('email_report_time', '18:30')
    
    print(f"⏰ Scheduling daily reports for {report_time}")
    schedule.every().day.at(report_time).do(send_daily_reports)
    
    print("📧 Email scheduler started. Press Ctrl+C to stop.")
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == '--send-now':
        send_daily_reports()
    else:
        schedule_daily_reports()