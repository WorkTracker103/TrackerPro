import os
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
