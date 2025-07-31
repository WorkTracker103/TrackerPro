import os
import json
import random
from datetime import datetime
from werkzeug.security import generate_password_hash

def generate_employee_data():
    """Generate realistic employee data"""
    
    # Create users data
    users = {
        'founder': {
            'password_hash': generate_password_hash('admin123'),
            'user_type': 'founder',
            'created_date': datetime.now().isoformat()
        }
    }
    
    # Employee names and details
    employee_names = [
        'John Smith', 'Sarah Johnson', 'Michael Davis', 'Emily Wilson', 'David Brown',
        'Jessica Taylor', 'Robert Anderson', 'Ashley Thompson', 'Christopher Garcia', 'Amanda Martinez',
        'Matthew Rodriguez', 'Lisa Miller', 'Daniel Jackson', 'Jennifer White', 'Anthony Lewis',
        'Michelle Lee', 'Kevin Walker', 'Nicole Hall', 'Ryan Allen', 'Stephanie Young'
    ]
    
    departments = ['Development', 'Design', 'Sales', 'Marketing', 'HR', 'Finance', 'Operations', 'Support']
    
    # Add 20 employees
    for i in range(1, 21):
        emp_id = f'EN{i}'
        users[emp_id] = {
            'password_hash': generate_password_hash('employee123'),
            'user_type': 'employee',
            'employee_id': emp_id,
            'employee_name': employee_names[i-1],
            'department': random.choice(departments),
            'created_date': datetime.now().isoformat()
        }
    
    # Save users
    with open('users.json', 'w') as f:
        json.dump(users, f, indent=2)
    
    print("✅ Created user accounts for 20 employees")
    
    # Generate employee tracking data
    work_hours = ['09:00', '09:15', '09:30', '09:45', '10:00', '10:15', '10:30', '10:45', 
                 '11:00', '11:15', '11:30', '11:45', '12:00', '12:15', '12:30', '12:45',
                 '13:00', '13:15', '13:30', '13:45', '14:00', '14:15', '14:30', '14:45',
                 '15:00', '15:15', '15:30', '15:45', '16:00', '16:15', '16:30', '16:45',
                 '17:00', '17:15', '17:30', '17:45']
    
    work_apps = ['Visual Studio Code', 'Excel', 'Word', 'PowerPoint', 'Slack', 'Zoom', 
                'Chrome - Work', 'Figma', 'Photoshop', 'AutoCAD', 'SAP', 'SQL Server',
                'IntelliJ IDEA', 'Jupyter Notebook', 'Tableau', 'Microsoft Teams']
    
    work_titles = ['Project Development', 'Data Analysis', 'Report Writing', 'Team Meeting',
                  'Code Review', 'Design Work', 'Client Presentation', 'Documentation',
                  'Database Query', 'Testing', 'Bug Fixing', 'Planning Session']
    
    distraction_apps = ['Chrome - YouTube', 'Facebook', 'Instagram', 'WhatsApp Web', 'Netflix',
                       'Games', 'Personal Email', 'Shopping Site', 'Twitter', 'TikTok',
                       'Reddit', 'Discord', 'Spotify', 'Amazon']
    
    distraction_titles = ['Entertainment', 'Social Media', 'Personal Browsing', 'Gaming',
                         'Online Shopping', 'Personal Chat', 'Music', 'News Reading']
    
    # Generate data for each employee
    for i in range(1, 21):
        emp_id = f'EN{i}'
        
        # Employee performance variations (some are better performers)
        performance_factor = random.uniform(0.6, 1.0)  # Random performance between 60-100%
        
        entries = []
        for hour in work_hours:
            # Determine activity type based on performance
            rand = random.random()
            
            if rand < 0.70 * performance_factor:  # Work activity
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
                distraction_flags = random.randint(2, 5)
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
                "screenshot_path": f"screenshots/{emp_id}_{hour.replace(':', '')}.png"
            })
        
        # Calculate totals
        total_work_time = len([e for e in entries if e['activity'] == 'active']) * 15
        total_break_time = len([e for e in entries if e['activity'] == 'break']) * 15
        
        employee_data = {
            "entries": entries,
            "total_work_time": total_work_time,
            "total_break_time": total_break_time,
            "employee_name": employee_names[i-1],
            "employee_id": emp_id,
            "department": random.choice(departments),
            "last_updated": datetime.now().isoformat()
        }
        
        # Save employee data
        with open(f'data/report_{emp_id}.json', 'w') as f:
            json.dump(employee_data, f, indent=2)
        
        print(f"✅ Generated data for {emp_id}")
    
    print(f"\n🎉 Successfully generated data for 20 employees!")
    print("\n📊 Employee Performance Summary:")
    
    # Show summary of generated data
    for i in range(1, 21):
        emp_id = f'EN{i}'
        with open(f'data/report_{emp_id}.json', 'r') as f:
            data = json.load(f)
        
        active_blocks = len([e for e in data['entries'] if e['activity'] == 'active'])
        work_score = sum(e['work_done_score'] for e in data['entries'])
        distractions = sum(e['distraction_flags'] for e in data['entries'])
        
        # Calculate productivity score
        productivity_score = max(0, min(100, active_blocks * 5 + work_score - distractions))
        
        print(f"{emp_id} ({employee_names[i-1]}): {productivity_score}% productivity, {active_blocks} active blocks, {distractions} distractions")

if __name__ == "__main__":
    # Ensure directories exist
    os.makedirs('data', exist_ok=True)
    os.makedirs('screenshots', exist_ok=True)
    
    generate_employee_data()