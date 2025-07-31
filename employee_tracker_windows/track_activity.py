import time
import json
import os
import psutil
import threading
from datetime import datetime
from PIL import ImageGrab
import requests
import schedule
from pynput import mouse, keyboard
import win32gui
import win32process

class ActivityTracker:
    def __init__(self, employee_id="EN1", server_url="http://localhost:5000"):
        self.employee_id = employee_id
        self.server_url = server_url
        self.last_activity_time = time.time()
        self.is_tracking = True
        self.current_app = ""
        self.current_tab = ""
        self.screenshot_interval = 300  # 5 minutes
        self.inactivity_threshold = 600  # 10 minutes
        
        # Activity tracking
        self.mouse_listener = None
        self.keyboard_listener = None
        
        # Ensure screenshots directory exists
        os.makedirs('screenshots', exist_ok=True)
        
    def start_tracking(self):
        """Start the activity tracking system"""
        print(f"Starting activity tracking for {self.employee_id}")
        
        # Start input listeners
        self.start_input_listeners()
        
        # Schedule screenshot capture
        schedule.every(5).minutes.do(self.capture_screenshot)
        
        # Schedule activity check
        schedule.every(1).minutes.do(self.check_activity)
        
        # Schedule cleanup
        schedule.every().day.at("00:00").do(self.cleanup_old_screenshots)
        
        # Main tracking loop
        while self.is_tracking:
            schedule.run_pending()
            time.sleep(1)
    
    def start_input_listeners(self):
        """Start mouse and keyboard listeners"""
        def on_mouse_activity(*args):
            self.last_activity_time = time.time()
        
        def on_keyboard_activity(*args):
            self.last_activity_time = time.time()
        
        self.mouse_listener = mouse.Listener(
            on_move=on_mouse_activity,
            on_click=on_mouse_activity,
            on_scroll=on_mouse_activity
        )
        
        self.keyboard_listener = keyboard.Listener(
            on_press=on_keyboard_activity,
            on_release=on_keyboard_activity
        )
        
        self.mouse_listener.start()
        self.keyboard_listener.start()
    
    def get_active_window_info(self):
        """Get information about the currently active window"""
        try:
            # Get active window handle
            hwnd = win32gui.GetForegroundWindow()
            
            # Get window title
            window_title = win32gui.GetWindowText(hwnd)
            
            # Get process ID
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            
            # Get process name
            try:
                process = psutil.Process(pid)
                process_name = process.name()
            except:
                process_name = "Unknown"
            
            return window_title, process_name
        except:
            return "Unknown", "Unknown"
    
    def capture_screenshot(self):
        """Capture and save screenshot"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshots/{self.employee_id}_{timestamp}.png"
            
            # Capture screenshot
            screenshot = ImageGrab.grab()
            screenshot.save(filename)
            
            print(f"Screenshot saved: {filename}")
            return filename
        except Exception as e:
            print(f"Error capturing screenshot: {e}")
            return None
    
    def check_activity(self):
        """Check current activity and send to server"""
        current_time = time.time()
        time_since_activity = current_time - self.last_activity_time
        
        # Determine activity status
        if time_since_activity > self.inactivity_threshold:
            activity_status = "sleep"
            work_score = 0
            distraction_flags = 0
        elif time_since_activity > 120:  # 2 minutes
            activity_status = "break"
            work_score = 1
            distraction_flags = 0
        else:
            activity_status = "active"
            work_score = self.calculate_work_score()
            distraction_flags = self.detect_distractions()
        
        # Get current window info
        tab_title, application = self.get_active_window_info()
        
        # Capture screenshot if active
        screenshot_path = ""
        if activity_status == "active":
            screenshot_path = self.capture_screenshot() or ""
        
        # Prepare data
        activity_data = {
            "employee_id": self.employee_id,
            "time_block": datetime.now().strftime("%H:%M"),
            "activity": activity_status,
            "work_done_score": work_score,
            "distraction_flags": distraction_flags,
            "tab_title": tab_title,
            "application": application,
            "screenshot_path": screenshot_path
        }
        
        # Send to server
        self.send_activity_data(activity_data)
    
    def calculate_work_score(self):
        """Calculate work productivity score based on current activity"""
        tab_title, application = self.get_active_window_info()
        
        # Basic scoring logic
        work_keywords = ["code", "work", "project", "document", "excel", "word", "development"]
        distraction_keywords = ["youtube", "facebook", "instagram", "twitter", "game", "entertainment"]
        
        score = 5  # Base score for being active
        
        # Check application and tab title for work-related content
        combined_text = (tab_title + " " + application).lower()
        
        for keyword in work_keywords:
            if keyword in combined_text:
                score += 2
                break
        
        for keyword in distraction_keywords:
            if keyword in combined_text:
                score = max(1, score - 3)
                break
        
        return min(10, max(0, score))
    
    def detect_distractions(self):
        """Detect distraction flags"""
        tab_title, application = self.get_active_window_info()
        
        distraction_keywords = [
            "youtube", "facebook", "instagram", "twitter", "tiktok",
            "netflix", "game", "entertainment", "social", "news"
        ]
        
        combined_text = (tab_title + " " + application).lower()
        
        distraction_count = 0
        for keyword in distraction_keywords:
            if keyword in combined_text:
                distraction_count += 1
        
        return min(5, distraction_count)
    
    def send_activity_data(self, data):
        """Send activity data to the server"""
        try:
            response = requests.post(
                f"{self.server_url}/api/track_activity",
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"Activity logged. Current score: {result.get('score', 0)}")
            else:
                print(f"Failed to send activity data: {response.status_code}")
                
        except Exception as e:
            print(f"Error sending activity data: {e}")
            # Save locally if server is unavailable
            self.save_activity_locally(data)
    
    def save_activity_locally(self, data):
        """Save activity data locally when server is unavailable"""
        filename = f"data/offline_{self.employee_id}_{datetime.now().strftime('%Y%m%d')}.json"
        
        # Load existing data
        try:
            with open(filename, 'r') as f:
                offline_data = json.load(f)
        except FileNotFoundError:
            offline_data = {"entries": []}
        
        # Add new entry
        offline_data["entries"].append(data)
        
        # Save back
        with open(filename, 'w') as f:
            json.dump(offline_data, f, indent=2)
    
    def cleanup_old_screenshots(self):
        """Remove screenshots older than 24 hours"""
        try:
            current_time = time.time()
            for filename in os.listdir('screenshots'):
                if filename.endswith('.png'):
                    filepath = os.path.join('screenshots', filename)
                    file_time = os.path.getctime(filepath)
                    
                    # If file is older than 24 hours, delete it
                    if current_time - file_time > 86400:  # 24 hours in seconds
                        os.remove(filepath)
                        print(f"Deleted old screenshot: {filename}")
                        
        except Exception as e:
            print(f"Error during cleanup: {e}")
    
    def stop_tracking(self):
        """Stop the activity tracking"""
        self.is_tracking = False
        
        if self.mouse_listener:
            self.mouse_listener.stop()
        
        if self.keyboard_listener:
            self.keyboard_listener.stop()
        
        print("Activity tracking stopped")

def main():
    """Main function to start activity tracking"""
    employee_id = os.environ.get('EMPLOYEE_ID', 'EN1')
    server_url = os.environ.get('SERVER_URL', 'http://localhost:5000')
    
    tracker = ActivityTracker(employee_id, server_url)
    
    try:
        tracker.start_tracking()
    except KeyboardInterrupt:
        print("\nStopping activity tracker...")
        tracker.stop_tracking()

if __name__ == "__main__":
    main()
