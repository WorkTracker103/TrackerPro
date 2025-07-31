# Employee Productivity Tracker - Windows Installation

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
