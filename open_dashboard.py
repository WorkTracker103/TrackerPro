import webbrowser
import time
import subprocess
import sys
import os
import requests
from threading import Thread

def check_server_running(url="http://localhost:5000", max_attempts=30):
    """Check if the Flask server is running"""
    for attempt in range(max_attempts):
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        
        print(f"Waiting for server to start... ({attempt + 1}/{max_attempts})")
        time.sleep(2)
    
    return False

def start_flask_server():
    """Start the Flask server in a separate process"""
    try:
        # Start the Flask application
        subprocess.Popen([sys.executable, "app.py"], 
                        stdout=subprocess.PIPE, 
                        stderr=subprocess.PIPE)
        print("Flask server started...")
        return True
    except Exception as e:
        print(f"Error starting Flask server: {e}")
        return False

def open_dashboard():
    """Open the dashboard in the default web browser"""
    dashboard_url = "http://localhost:5000"
    
    print("🚀 Starting Employee Tracker Dashboard...")
    
    # Start Flask server
    if start_flask_server():
        # Wait for server to be ready
        if check_server_running(dashboard_url):
            print("✅ Server is running!")
            print(f"🌐 Opening dashboard at {dashboard_url}")
            
            # Open dashboard in browser
            webbrowser.open(dashboard_url)
            
            print("\n" + "="*50)
            print("📊 EMPLOYEE TRACKER DASHBOARD")
            print("="*50)
            print(f"🔗 URL: {dashboard_url}")
            print("👤 Default Login:")
            print("   Username: founder")
            print("   Password: admin123")
            print("\n📋 Available Pages:")
            print("   • Dashboard: /dashboard")
            print("   • Employee Comparison: /compare")
            print("   • Admin Panel: /admin")
            print("\n💡 Features:")
            print("   • Real-time activity tracking")
            print("   • Productivity scoring")
            print("   • Screenshot monitoring")
            print("   • Multi-employee comparison")
            print("   • Daily report generation")
            print("   • Email notifications")
            print("\n🔧 Admin Functions:")
            print("   • Add/remove employees")
            print("   • Configure break times")
            print("   • Reset employee data")
            print("   • Export CSV reports")
            print("="*50)
            print("\n⚡ Server is running. Keep this window open!")
            print("🛑 Press Ctrl+C to stop the server")
            
            # Keep the script running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Shutting down dashboard...")
                
        else:
            print("❌ Failed to start server within timeout period")
    else:
        print("❌ Failed to start Flask server")

def install_dependencies():
    """Install required dependencies"""
    dependencies = [
        "flask",
        "flask-sqlalchemy",
        "werkzeug",
        "pillow",
        "psutil",
        "requests",
        "schedule",
        "pynput",
        "pywin32"
    ]
    
    print("📦 Installing dependencies...")
    for dep in dependencies:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", dep])
            print(f"✅ Installed {dep}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {dep}")

def setup_directories():
    """Create necessary directories"""
    directories = ['data', 'screenshots', 'templates', 'static']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Created directory: {directory}")

def main():
    """Main function"""
    print("🔧 Setting up Employee Tracker Dashboard...")
    
    # Setup directories
    setup_directories()
    
    # Check if we need to install dependencies
    if len(sys.argv) > 1 and sys.argv[1] == "--install-deps":
        install_dependencies()
    
    # Open dashboard
    open_dashboard()

if __name__ == "__main__":
    main()
