import smtplib
import json
import os
import csv
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, timedelta
import schedule
import time

class EmailReporter:
    def __init__(self):
        self.smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.environ.get('SMTP_PORT', '587'))
        self.email_user = os.environ.get('EMAIL_USER', '')
        self.email_password = os.environ.get('EMAIL_PASSWORD', '')
        self.founder_email = os.environ.get('FOUNDER_EMAIL', 'founder@company.com')
        
    def load_employee_data(self, employee_id):
        """Load employee data from JSON file"""
        try:
            with open(f'data/report_{employee_id}.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"entries": [], "total_work_time": 0, "total_break_time": 0}
    
    def calculate_daily_stats(self, entries):
        """Calculate daily statistics from entries"""
        today = datetime.now().strftime('%Y-%m-%d')
        today_entries = [e for e in entries if e.get('timestamp', '').startswith(today)]
        
        stats = {
            'total_entries': len(today_entries),
            'active_time': len([e for e in today_entries if e.get('activity') == 'active']),
            'break_time': len([e for e in today_entries if e.get('activity') == 'break']),
            'sleep_time': len([e for e in today_entries if e.get('activity') == 'sleep']),
            'total_work_score': sum(e.get('work_done_score', 0) for e in today_entries),
            'total_distractions': sum(e.get('distraction_flags', 0) for e in today_entries),
            'productivity_score': 0
        }
        
        # Calculate productivity score
        if stats['total_entries'] > 0:
            active_blocks = stats['active_time']
            work_done_score = stats['total_work_score']
            distraction_penalty = stats['total_distractions']
            
            base_score = active_blocks * 5 + work_done_score
            stats['productivity_score'] = max(0, min(100, base_score - distraction_penalty))
        
        return stats
    
    def generate_csv_report(self, employee_id, data):
        """Generate CSV report for employee"""
        today = datetime.now().strftime('%Y-%m-%d')
        csv_filename = f'data/daily_report_{employee_id}_{today}.csv'
        
        entries = data.get('entries', [])
        today_entries = [e for e in entries if e.get('timestamp', '').startswith(today)]
        
        with open(csv_filename, 'w', newline='') as csvfile:
            fieldnames = ['timestamp', 'time_block', 'activity', 'work_done_score', 
                         'distraction_flags', 'tab_title', 'application']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for entry in today_entries:
                writer.writerow({
                    'timestamp': entry.get('timestamp', ''),
                    'time_block': entry.get('time_block', ''),
                    'activity': entry.get('activity', ''),
                    'work_done_score': entry.get('work_done_score', 0),
                    'distraction_flags': entry.get('distraction_flags', 0),
                    'tab_title': entry.get('tab_title', ''),
                    'application': entry.get('application', '')
                })
        
        return csv_filename
    
    def create_email_report(self, employee_stats):
        """Create HTML email report"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; text-align: center; }}
                .employee {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; }}
                .stats {{ display: flex; justify-content: space-around; margin: 10px 0; }}
                .stat {{ text-align: center; }}
                .score {{ font-size: 24px; font-weight: bold; }}
                .high {{ color: green; }}
                .medium {{ color: orange; }}
                .low {{ color: red; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📊 Daily Productivity Report</h1>
                <p>Date: {today}</p>
            </div>
        """
        
        for employee_id, stats in employee_stats.items():
            score_class = "high" if stats['productivity_score'] >= 80 else "medium" if stats['productivity_score'] >= 60 else "low"
            
            html_content += f"""
            <div class="employee">
                <h2>Employee: {employee_id}</h2>
                <div class="stats">
                    <div class="stat">
                        <div class="score {score_class}">{stats['productivity_score']}</div>
                        <div>Productivity Score</div>
                    </div>
                    <div class="stat">
                        <div class="score">{stats['active_time']}</div>
                        <div>Active Blocks</div>
                    </div>
                    <div class="stat">
                        <div class="score">{stats['break_time']}</div>
                        <div>Break Blocks</div>
                    </div>
                    <div class="stat">
                        <div class="score">{stats['total_distractions']}</div>
                        <div>Distractions</div>
                    </div>
                </div>
                <p><strong>Work Score:</strong> {stats['total_work_score']}</p>
                <p><strong>Total Entries:</strong> {stats['total_entries']}</p>
            </div>
            """
        
        html_content += """
        </body>
        </html>
        """
        
        return html_content
    
    def send_daily_report(self):
        """Send daily report email to founder"""
        if not self.email_user or not self.email_password:
            print("Email credentials not configured. Skipping email report.")
            return
        
        try:
            # Collect data for all employees
            employee_stats = {}
            csv_files = []
            
            # Get all employee report files
            data_files = [f for f in os.listdir('data') if f.startswith('report_EN') and f.endswith('.json')]
            
            for file in data_files:
                employee_id = file.replace('report_', '').replace('.json', '')
                data = self.load_employee_data(employee_id)
                stats = self.calculate_daily_stats(data.get('entries', []))
                employee_stats[employee_id] = stats
                
                # Generate CSV report
                csv_file = self.generate_csv_report(employee_id, data)
                csv_files.append(csv_file)
            
            if not employee_stats:
                print("No employee data found. Skipping email report.")
                return
            
            # Create email
            msg = MIMEMultipart('alternative')
            msg['From'] = self.email_user
            msg['To'] = self.founder_email
            msg['Subject'] = f"Daily Productivity Report - {datetime.now().strftime('%Y-%m-%d')}"
            
            # Create HTML content
            html_content = self.create_email_report(employee_stats)
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Attach CSV files
            for csv_file in csv_files:
                if os.path.exists(csv_file):
                    with open(csv_file, "rb") as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {os.path.basename(csv_file)}'
                    )
                    msg.attach(part)
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_user, self.email_password)
            
            text = msg.as_string()
            server.sendmail(self.email_user, self.founder_email, text)
            server.quit()
            
            print(f"Daily report sent successfully to {self.founder_email}")
            
            # Clean up CSV files
            for csv_file in csv_files:
                try:
                    os.remove(csv_file)
                except:
                    pass
                    
        except Exception as e:
            print(f"Error sending daily report: {e}")
    
    def schedule_daily_reports(self):
        """Schedule daily reports to be sent at end of day"""
        schedule.every().day.at("18:00").do(self.send_daily_report)
        
        print("Email reporter scheduled. Daily reports will be sent at 6:00 PM")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

def main():
    """Main function to start email reporter"""
    reporter = EmailReporter()
    
    # Send immediate test report
    if len(os.sys.argv) > 1 and os.sys.argv[1] == "test":
        reporter.send_daily_report()
    else:
        # Schedule daily reports
        reporter.schedule_daily_reports()

if __name__ == "__main__":
    main()
