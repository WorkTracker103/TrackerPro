@echo off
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
echo Set oLink = oShell.CreateShortcut(oShell.SpecialFolders("Desktop") ^& "\Employee Tracker Admin.lnk") >> create_shortcuts.vbs
echo oLink.TargetPath = "%CD%\start_admin.bat" >> create_shortcuts.vbs
echo oLink.WorkingDirectory = "%CD%" >> create_shortcuts.vbs
echo oLink.IconLocation = "%CD%\admin.ico" >> create_shortcuts.vbs
echo oLink.Save >> create_shortcuts.vbs

echo Set oLink = oShell.CreateShortcut(oShell.SpecialFolders("Desktop") ^& "\Employee Tracker.lnk") >> create_shortcuts.vbs
echo oLink.TargetPath = "%CD%\start_employee.bat" >> create_shortcuts.vbs
echo oLink.WorkingDirectory = "%CD%" >> create_shortcuts.vbs
echo oLink.IconLocation = "%CD%\employee.ico" >> create_shortcuts.vbs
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
