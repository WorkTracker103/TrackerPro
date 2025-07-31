import os
import json
from datetime import datetime
from werkzeug.security import generate_password_hash
import models
from app import app, db

def initialize_database():
    """Initialize the database with default data"""
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created successfully")
        
        # Initialize default users if users.json doesn't exist
        if not os.path.exists('users.json'):
            users = {
                'founder': {
                    'password_hash': generate_password_hash('admin123'),
                    'user_type': 'founder',
                    'created_date': datetime.now().isoformat()
                },
                'EN1': {
                    'password_hash': generate_password_hash('employee123'),
                    'user_type': 'employee',
                    'employee_id': 'EN1',
                    'created_date': datetime.now().isoformat()
                },
                'EN2': {
                    'password_hash': generate_password_hash('employee123'),
                    'user_type': 'employee',
                    'employee_id': 'EN2',
                    'created_date': datetime.now().isoformat()
                }
            }
            
            with open('users.json', 'w') as f:
                json.dump(users, f, indent=2)
            
            print("✅ Default users created:")
            print("   👤 Founder - Username: founder, Password: admin123")
            print("   👤 Employee 1 - Username: EN1, Password: employee123")
            print("   👤 Employee 2 - Username: EN2, Password: employee123")
        
        # Initialize default configuration if config.json doesn't exist
        if not os.path.exists('config.json'):
            config = {
                "break_time_minutes": 30,
                "auto_sleep_minutes": 10,
                "screenshot_interval_minutes": 5,
                "pricing_per_user": 199,
                "company_name": "Your Company",
                "founder_email": "founder@company.com"
            }
            
            with open('config.json', 'w') as f:
                json.dump(config, f, indent=2)
            
            print("✅ Default configuration created")
        
        # Create sample employee data files
        sample_employees = ['EN1', 'EN2', 'EN3', 'EN4', 'EN5', 'EN6', 'EN7', 'EN8', 'EN9', 'EN10', 
                           'EN11', 'EN12', 'EN13', 'EN14', 'EN15', 'EN16', 'EN17', 'EN18', 'EN19', 'EN20']
        for emp_id in sample_employees:
            filename = f'data/report_{emp_id}.json'
            if not os.path.exists(filename):
                # Create realistic sample data for demonstration
                import random
                
                # Generate realistic activity entries for the day
                entries = []
                work_hours = ['09:00', '09:15', '09:30', '09:45', '10:00', '10:15', '10:30', '10:45', 
                             '11:00', '11:15', '11:30', '11:45', '12:00', '12:15', '12:30', '12:45',
                             '13:00', '13:15', '13:30', '13:45', '14:00', '14:15', '14:30', '14:45',
                             '15:00', '15:15', '15:30', '15:45', '16:00', '16:15', '16:30', '16:45',
                             '17:00', '17:15', '17:30', '17:45']
                
                work_apps = ['Visual Studio Code', 'Excel', 'Word', 'PowerPoint', 'Slack', 'Zoom', 
                            'Chrome - Work', 'Figma', 'Photoshop', 'AutoCAD', 'SAP', 'SQL Server']
                work_titles = ['Project Development', 'Data Analysis', 'Report Writing', 'Team Meeting',
                              'Code Review', 'Design Work', 'Client Presentation', 'Documentation']
                
                distraction_apps = ['Chrome - YouTube', 'Facebook', 'Instagram', 'WhatsApp Web', 'Netflix',
                                   'Games', 'Personal Email', 'Shopping Site']
                distraction_titles = ['Entertainment', 'Social Media', 'Personal Browsing', 'Gaming',
                                     'Online Shopping', 'Personal Chat']
                
                # Employee performance variations
                emp_num = int(emp_id[2:]) if len(emp_id) > 2 and emp_id[2:].isdigit() else 1
                performance_factor = 1.0 - (emp_num * 0.02)  # Slight variation in performance
                
                for hour in work_hours:
                    # Determine activity type
                    rand = random.random()
                    if rand < 0.75 * performance_factor:  # Work activity
                        activity = "active"
                        work_score = random.randint(6, 10)
                        distraction_flags = random.randint(0, 1)
                        app = random.choice(work_apps)
                        title = random.choice(work_titles)
                    elif rand < 0.85:  # Break activity
                        activity = "break"
                        work_score = random.randint(1, 3)
                        distraction_flags = 0
                        app = "System Idle"
                        title = "Break Time"
                    elif rand < 0.95:  # Distraction activity
                        activity = "active"
                        work_score = random.randint(1, 4)
                        distraction_flags = random.randint(2, 4)
                        app = random.choice(distraction_apps)
                        title = random.choice(distraction_titles)
                    else:  # Sleep/Idle
                        activity = "sleep"
                        work_score = 0
                        distraction_flags = 0
                        app = "System Idle"
                        title = "Away"
                    
                    entries.append({
                        "timestamp": datetime.now().isoformat(),
                        "time_block": hour,
                        "activity": activity,
                        "work_done_score": work_score,
                        "distraction_flags": distraction_flags,
                        "tab_title": title,
                        "application": app,
                        "screenshot_path": ""
                    })
                
                # Calculate totals
                total_work_time = len([e for e in entries if e['activity'] == 'active']) * 15  # 15 min blocks
                total_break_time = len([e for e in entries if e['activity'] == 'break']) * 15
                
                sample_data = {
                    "entries": entries,
                    "total_work_time": total_work_time,
                    "total_break_time": total_break_time
                }
                
                with open(filename, 'w') as f:
                    json.dump(sample_data, f, indent=2)
                
                print(f"✅ Sample data created for {emp_id}")
        
        print("\n🎉 Database initialization completed successfully!")
        print("\n📋 Next Steps:")
        print("1. Run 'python app.py' to start the dashboard")
        print("2. Open http://localhost:5000 in your browser")
        print("3. Login with founder credentials")
        print("4. Start activity tracking with 'python track_activity.py'")

def reset_database():
    """Reset the database and recreate with fresh data"""
    with app.app_context():
        # Drop all tables
        db.drop_all()
        print("🗑️ Database tables dropped")
        
        # Remove existing files
        files_to_remove = ['users.json', 'config.json']
        for filename in files_to_remove:
            if os.path.exists(filename):
                os.remove(filename)
                print(f"🗑️ Removed {filename}")
        
        # Remove data files
        if os.path.exists('data'):
            for filename in os.listdir('data'):
                if filename.endswith('.json'):
                    os.remove(os.path.join('data', filename))
                    print(f"🗑️ Removed data/{filename}")
        
        # Reinitialize
        initialize_database()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "reset":
        print("🔄 Resetting database...")
        reset_database()
    else:
        print("🚀 Initializing database...")
        initialize_database()
