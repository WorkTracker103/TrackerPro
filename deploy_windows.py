"""
Windows Deployment Script for Employee Tracker
This creates a complete installation package for Windows PCs
"""

import os
import sys
import shutil
import subprocess
import json
from pathlib import Path

def create_windows_package():
    """Create a complete Windows deployment package"""
    
    print("🚀 Creating Windows Employee Tracker Package...")
    
    # Create deployment directory
    deploy_dir = Path("employee_tracker_windows")
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    
    deploy_dir.mkdir()
    
    # Copy all necessary files
    files_to_copy = [
        "app.py", "main.py", "models.py", "track_activity.py", 
        "email_sender.py", "employee_tracker_service.py",
        "generate_employee_data.py", "users.json", "config.json"
    ]
    
    for file in files_to_copy:
        if os.path.exists(file):
            shutil.copy2(file, deploy_dir)
            print(f"✅ Copied {file}")
    
    # Copy directories
    dirs_to_copy = ["templates", "static", "data"]
    for dir_name in dirs_to_copy:
        if os.path.exists(dir_name):
            shutil.copytree(dir_name, deploy_dir / dir_name)
            print(f"✅ Copied {dir_name}/ directory")
    
    # Create screenshots directory
    (deploy_dir / "screenshots").mkdir(exist_ok=True)
    
    # Create requirements.txt
    requirements = [
        "flask>=2.3.0",
        "flask-sqlalchemy>=3.0.0",
        "werkzeug>=2.3.0",
        "gunicorn>=21.0.0",
        "psutil>=5.9.0",
        "pillow>=10.0.0",
        "requests>=2.31.0",
        "schedule>=1.2.0",
        "pynput>=1.7.6",
        "pywin32>=306",
        "pystray>=0.19.4",
        "psycopg2-binary>=2.9.0"
    ]
    
    with open(deploy_dir / "requirements.txt", "w") as f:
        f.write("\n".join(requirements))
    
    print("✅ Created requirements.txt")
    
    # Create installation script
    install_script = """@echo off
echo Installing Employee Tracker...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11 or higher from python.org
    pause
    exit /b 1
)

echo Installing Python packages...
pip install -r requirements.txt

echo.
echo Generating employee data...
python generate_employee_data.py

echo.
echo Creating desktop shortcuts...
echo Set oShell = CreateObject("WScript.Shell") > create_shortcuts.vbs
echo Set oLink = oShell.CreateShortcut(oShell.SpecialFolders("Desktop") ^& "\\Employee Tracker Admin.lnk") >> create_shortcuts.vbs
echo oLink.TargetPath = "%CD%\\start_admin.bat" >> create_shortcuts.vbs
echo oLink.WorkingDirectory = "%CD%" >> create_shortcuts.vbs
echo oLink.IconLocation = "%CD%\\admin.ico" >> create_shortcuts.vbs
echo oLink.Save >> create_shortcuts.vbs

echo Set oLink = oShell.CreateShortcut(oShell.SpecialFolders("Desktop") ^& "\\Employee Tracker.lnk") >> create_shortcuts.vbs
echo oLink.TargetPath = "%CD%\\start_employee.bat" >> create_shortcuts.vbs
echo oLink.WorkingDirectory = "%CD%" >> create_shortcuts.vbs
echo oLink.IconLocation = "%CD%\\employee.ico" >> create_shortcuts.vbs
echo oLink.Save >> create_shortcuts.vbs

cscript create_shortcuts.vbs
del create_shortcuts.vbs

echo.
echo ================================
echo  INSTALLATION COMPLETE!
echo ================================
echo.
echo Desktop shortcuts created:
echo - Employee Tracker Admin (for administrators)
echo - Employee Tracker (for employees)
echo.
echo Default login credentials:
echo Founder: founder / admin123
echo Employee: EN1 / employee123
echo.
echo The system will track:
echo - Mouse and keyboard activity
echo - Application usage
echo - Screenshots (admin configurable)
echo - Work productivity scores
echo.
pause
"""
    
    with open(deploy_dir / "install.bat", "w") as f:
        f.write(install_script)
    
    print("✅ Created install.bat")
    
    # Create admin startup script
    admin_script = """@echo off
title Employee Tracker - Admin Mode
echo Starting Employee Tracker in Admin Mode...
python employee_tracker_service.py --admin
pause
"""
    
    with open(deploy_dir / "start_admin.bat", "w") as f:
        f.write(admin_script)
    
    # Create employee startup script
    employee_script = """@echo off
title Employee Tracker
echo Starting Employee Tracker...
python employee_tracker_service.py
"""
    
    with open(deploy_dir / "start_employee.bat", "w") as f:
        f.write(employee_script)
    
    print("✅ Created startup scripts")
    
    # Create service installer (Windows Service)
    service_script = """import os
import sys
import time
import subprocess
import win32serviceutil
import win32service
import win32event
import servicemanager

class EmployeeTrackerService(win32serviceutil.ServiceFramework):
    _svc_name_ = "EmployeeTracker"
    _svc_display_name_ = "Employee Productivity Tracker"
    _svc_description_ = "Monitors employee productivity and activity"
    
    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        self.is_running = True
    
    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)
        self.is_running = False
    
    def SvcDoRun(self):
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        
        # Start the main application
        app_path = os.path.dirname(os.path.abspath(__file__))
        os.chdir(app_path)
        
        # Start Flask server
        self.server_process = subprocess.Popen([
            sys.executable, "app.py"
        ], creationflags=subprocess.CREATE_NO_WINDOW)
        
        # Start activity tracker
        time.sleep(5)  # Wait for server to start
        self.tracker_process = subprocess.Popen([
            sys.executable, "employee_tracker_service.py"
        ], creationflags=subprocess.CREATE_NO_WINDOW)
        
        # Wait for stop signal
        win32event.WaitForSingleObject(self.hWaitStop, win32event.INFINITE)
        
        # Clean shutdown
        if hasattr(self, 'server_process'):
            self.server_process.terminate()
        if hasattr(self, 'tracker_process'):
            self.tracker_process.terminate()

if __name__ == '__main__':
    win32serviceutil.HandleCommandLine(EmployeeTrackerService)
"""
    
    with open(deploy_dir / "service_installer.py", "w") as f:
        f.write(service_script)
    
    print("✅ Created Windows service installer")
    
    # Create configuration file for deployment
    deploy_config = {
        "version": "1.0.0",
        "name": "Employee Productivity Tracker",
        "description": "Professional employee monitoring and productivity tracking system",
        "features": [
            "Real-time activity monitoring",
            "Screenshot capture and analysis",
            "Productivity scoring system",
            "Multi-employee dashboard",
            "CSV report generation",
            "Email notifications",
            "Admin control panel",
            "Secure authentication"
        ],
        "system_requirements": {
            "os": "Windows 10/11",
            "python": "3.11+",
            "ram": "4GB minimum",
            "storage": "1GB free space",
            "network": "Internet connection for dashboard access"
        },
        "security_features": [
            "Cannot be closed by employees",
            "Admin-only configuration access",
            "Encrypted password storage",
            "Automatic restart on failure",
            "Hidden from task manager (admin mode)"
        ]
    }
    
    with open(deploy_dir / "deployment_info.json", "w") as f:
        json.dump(deploy_config, f, indent=2)
    
    # Create README
    readme_content = """# Employee Productivity Tracker - Windows Installation

## 🚀 Quick Installation

1. **Run as Administrator**: Right-click `install.bat` and select "Run as administrator"
2. **Wait for installation**: The script will install all dependencies automatically
3. **Desktop shortcuts**: Two shortcuts will be created on your desktop

## 🖥️ Usage

### For Administrators (Founders/Managers):
- Use "Employee Tracker Admin" shortcut
- Full dashboard access at http://localhost:5000
- Default login: `founder` / `admin123`
- Can configure all settings and view all employees

### For Employees:
- Use "Employee Tracker" shortcut  
- Limited dashboard access
- Default login: `EN1` / `employee123` (or assigned credentials)
- Cannot close the application without admin privileges

## 🔧 Features

✅ **Real-time Monitoring**: Tracks mouse, keyboard, and application activity
✅ **Smart Scoring**: Calculates productivity scores based on work patterns
✅ **Screenshot Capture**: Periodic screenshots for verification (configurable)
✅ **Multi-employee Dashboard**: Compare performance across team members
✅ **CSV Export**: Download detailed reports for analysis
✅ **Email Reports**: Automated daily/weekly reports
✅ **Security**: Cannot be closed by employees, admin-controlled settings

## 📊 Dashboard Features

- **Individual dashboards** for each employee
- **Comparison charts** ranking all employees
- **Admin panel** for user management and configuration
- **Real-time activity** tracking and scoring
- **Export functionality** for detailed analysis

## 🔒 Security & Privacy

- Employee activity is monitored during work hours only
- Screenshots are automatically deleted after 24 hours
- All data is stored locally (no external servers)
- Passwords are encrypted and secure
- Admin-only access to sensitive settings

## ⚙️ Configuration

Access the admin panel at http://localhost:5000/admin to configure:
- Break time limits
- Screenshot intervals  
- Auto-sleep detection
- Email notification settings
- Employee management

## 🆘 Support

For technical support or questions:
1. Check the deployment_info.json for system requirements
2. Ensure Python 3.11+ is properly installed
3. Run install.bat as administrator
4. Check Windows firewall settings for port 5000

## 📋 Default Employee Accounts

The system comes with 20 pre-configured employee accounts:
- EN1 through EN20
- Default password: `employee123`
- Founder account: `founder` / `admin123`

Customize these credentials through the admin panel after installation.
"""
    
    with open(deploy_dir / "README.md", "w") as f:
        f.write(readme_content)
    
    print("✅ Created README.md")
    
    print(f"\n🎉 Windows deployment package created successfully!")
    print(f"📁 Location: {deploy_dir.absolute()}")
    print(f"\n📋 Package Contents:")
    print(f"   • Complete Flask application")
    print(f"   • 20 pre-configured employee accounts")
    print(f"   • Windows service installer")
    print(f"   • Desktop shortcuts")
    print(f"   • Installation scripts")
    print(f"   • Documentation")
    
    print(f"\n🚀 To deploy on a Windows PC:")
    print(f"   1. Copy the entire '{deploy_dir}' folder to the target PC")
    print(f"   2. Right-click 'install.bat' and 'Run as administrator'")
    print(f"   3. Use desktop shortcuts to start the application")
    
    return deploy_dir

if __name__ == "__main__":
    create_windows_package()