import os
import json
from datetime import datetime
from werkzeug.security import generate_password_hash
from app import app, db
import models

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
        sample_employees = ['EN1', 'EN2']
        for emp_id in sample_employees:
            filename = f'data/report_{emp_id}.json'
            if not os.path.exists(filename):
                # Create sample data for demonstration
                sample_data = {
                    "entries": [
                        {
                            "timestamp": datetime.now().isoformat(),
                            "time_block": "09:00",
                            "activity": "active",
                            "work_done_score": 8,
                            "distraction_flags": 0,
                            "tab_title": "Project Development",
                            "application": "Visual Studio Code",
                            "screenshot_path": ""
                        },
                        {
                            "timestamp": datetime.now().isoformat(),
                            "time_block": "09:05",
                            "activity": "active",
                            "work_done_score": 7,
                            "distraction_flags": 1,
                            "tab_title": "Email Client",
                            "application": "Outlook",
                            "screenshot_path": ""
                        }
                    ],
                    "total_work_time": 120,  # 2 hours in minutes
                    "total_break_time": 30   # 30 minutes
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
