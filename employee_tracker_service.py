import os
import sys
import time
import json
import threading
import subprocess
import tkinter as tk
from tkinter import messagebox
import win32gui
import win32con
import win32api
import win32process
from track_activity import ActivityTracker
import requests
import logging

class EmployeeTrackerService:
    def __init__(self):
        self.is_running = False
        self.tracker = None
        self.server_process = None
        self.admin_mode = False
        self.employee_id = os.environ.get('EMPLOYEE_ID', 'EN1')
        self.server_url = os.environ.get('SERVER_URL', 'http://localhost:5000')
        
        # Setup logging
        logging.basicConfig(
            filename='tracker_service.log',
            level=logging.INFO,
            format='%(asctime)s - %(message)s'
        )
        
        # Check if running as admin
        self.check_admin_privileges()
        
    def check_admin_privileges(self):
        """Check if running with admin privileges"""
        try:
            import ctypes
            self.admin_mode = ctypes.windll.shell32.IsUserAnAdmin()
        except:
            self.admin_mode = False
    
    def hide_from_taskbar(self):
        """Hide the application from taskbar and task manager (admin only)"""
        if not self.admin_mode:
            return
        
        try:
            # Get current process window
            hwnd = win32gui.GetForegroundWindow()
            
            # Hide from taskbar
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE,
                                 win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE) | win32con.WS_EX_TOOLWINDOW)
            
            # Hide window
            win32gui.ShowWindow(hwnd, win32con.SW_HIDE)
            
        except Exception as e:
            logging.error(f"Error hiding window: {e}")
    
    def prevent_task_manager(self):
        """Prevent access to task manager (admin mode only)"""
        if not self.admin_mode:
            return
        
        def block_task_manager():
            while self.is_running:
                try:
                    # Find task manager windows
                    def enum_windows_callback(hwnd, windows):
                        if win32gui.IsWindowVisible(hwnd):
                            window_title = win32gui.GetWindowText(hwnd)
                            if 'task manager' in window_title.lower() or 'taskmgr' in window_title.lower():
                                win32gui.CloseWindow(hwnd)
                        return True
                    
                    win32gui.EnumWindows(enum_windows_callback, [])
                    
                except Exception as e:
                    logging.error(f"Error blocking task manager: {e}")
                
                time.sleep(1)
        
        # Run in separate thread
        threading.Thread(target=block_task_manager, daemon=True).start()
    
    def start_flask_server(self):
        """Start the Flask server"""
        try:
            self.server_process = subprocess.Popen(
                [sys.executable, "app.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW  # Hide console window
            )
            logging.info("Flask server started")
            return True
        except Exception as e:
            logging.error(f"Error starting Flask server: {e}")
            return False
    
    def start_tracking(self):
        """Start the activity tracking"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start Flask server
        if not self.start_flask_server():
            messagebox.showerror("Error", "Failed to start server")
            return
        
        # Wait for server to start
        time.sleep(5)
        
        # Start activity tracker
        self.tracker = ActivityTracker(self.employee_id, self.server_url)
        
        # Start tracking in separate thread
        self.tracking_thread = threading.Thread(target=self.run_tracker, daemon=True)
        self.tracking_thread.start()
        
        # Hide application if admin mode
        if self.admin_mode:
            self.hide_from_taskbar()
            self.prevent_task_manager()
        
        logging.info(f"Started tracking for employee {self.employee_id}")
    
    def run_tracker(self):
        """Run the activity tracker"""
        try:
            self.tracker.start_tracking()
        except Exception as e:
            logging.error(f"Tracking error: {e}")
            self.restart_tracking()
    
    def restart_tracking(self):
        """Restart tracking if it stops"""
        if not self.is_running:
            return
        
        logging.info("Restarting tracking...")
        time.sleep(10)  # Wait before restarting
        
        if self.is_running:
            self.tracker = ActivityTracker(self.employee_id, self.server_url)
            self.run_tracker()
    
    def stop_tracking(self):
        """Stop the tracking (admin only)"""
        if not self.admin_mode:
            messagebox.showerror("Access Denied", "Only administrators can stop tracking")
            return
        
        self.is_running = False
        
        if self.tracker:
            self.tracker.stop_tracking()
        
        if self.server_process:
            self.server_process.terminate()
        
        logging.info("Tracking stopped")
    
    def show_admin_panel(self):
        """Show admin control panel"""
        if not self.admin_mode:
            messagebox.showerror("Access Denied", "Administrator privileges required")
            return
        
        # Open admin panel in browser
        import webbrowser
        webbrowser.open(f"{self.server_url}/admin")
    
    def create_system_tray(self):
        """Create system tray icon"""
        try:
            import pystray
            from PIL import Image
            
            # Create a simple icon
            image = Image.new('RGB', (64, 64), color='red')
            
            def on_quit(icon, item):
                if self.admin_mode:
                    self.stop_tracking()
                    icon.stop()
                else:
                    messagebox.showwarning("Access Denied", "Only administrators can close this application")
            
            def on_admin(icon, item):
                self.show_admin_panel()
            
            def on_status(icon, item):
                status = "Running" if self.is_running else "Stopped"
                messagebox.showinfo("Tracker Status", f"Employee Tracker: {status}\nEmployee ID: {self.employee_id}")
            
            menu = pystray.Menu(
                pystray.MenuItem("Status", on_status),
                pystray.MenuItem("Admin Panel", on_admin),
                pystray.MenuItem("Quit", on_quit)
            )
            
            icon = pystray.Icon("EmployeeTracker", image, "Employee Tracker", menu)
            icon.run()
            
        except ImportError:
            # Fallback to basic window
            self.create_basic_window()
    
    def create_basic_window(self):
        """Create basic control window"""
        root = tk.Tk()
        root.title("Employee Tracker")
        root.geometry("300x200")
        
        # Prevent closing by employees
        def on_closing():
            if self.admin_mode:
                self.stop_tracking()
                root.destroy()
            else:
                messagebox.showwarning("Access Denied", "Only administrators can close this application")
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        tk.Label(root, text=f"Employee Tracker\nID: {self.employee_id}", font=("Arial", 12)).pack(pady=20)
        
        status_label = tk.Label(root, text="Status: Starting...", fg="orange")
        status_label.pack(pady=10)
        
        def update_status():
            if self.is_running:
                status_label.config(text="Status: Running", fg="green")
            else:
                status_label.config(text="Status: Stopped", fg="red")
            root.after(1000, update_status)
        
        if self.admin_mode:
            tk.Button(root, text="Admin Panel", command=self.show_admin_panel).pack(pady=5)
            tk.Button(root, text="Stop Tracking", command=self.stop_tracking).pack(pady=5)
        else:
            tk.Label(root, text="Admin access required for controls", fg="gray").pack(pady=10)
        
        update_status()
        
        # Minimize to system tray
        root.iconify()
        
        root.mainloop()

def main():
    """Main function"""
    # Check for admin argument
    if len(sys.argv) > 1 and sys.argv[1] == "--admin":
        # Request admin privileges
        try:
            import ctypes
            if not ctypes.windll.shell32.IsUserAnAdmin():
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
                return
        except:
            pass
    
    # Create and start service
    service = EmployeeTrackerService()
    
    # Auto-start tracking
    service.start_tracking()
    
    # Create UI
    try:
        service.create_system_tray()
    except:
        service.create_basic_window()

if __name__ == "__main__":
    main()