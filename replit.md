# Employee Tracker System

## Overview

This is a comprehensive employee productivity tracking system built with Flask that monitors employee activity, captures screenshots, tracks work patterns, and generates productivity reports. The system includes role-based access control with separate dashboards for employees and founders.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask web application with SQLAlchemy ORM
- **Database**: SQLite (default) with PostgreSQL support via DATABASE_URL environment variable
- **Authentication**: Session-based authentication with password hashing using Werkzeug
- **File Storage**: Local file system for screenshots and JSON data files

### Frontend Architecture
- **Templates**: Jinja2 templating engine with Bootstrap 5 for responsive UI
- **Styling**: Custom CSS with Font Awesome icons
- **Charts**: Chart.js for data visualization
- **Interactive Elements**: JavaScript for dynamic dashboard updates

### Data Storage
- **Primary Database**: SQLAlchemy models for structured data (employees, activity logs, reports)
- **Configuration**: JSON files for system settings and user data
- **Screenshots**: Local file system storage with automatic cleanup
- **Reports**: CSV export functionality for data analysis

## Key Components

### Authentication System
- User types: 'founder' and 'employee'
- Password hashing with Werkzeug security
- Session management with Flask sessions
- User data stored in users.json file with employee names and departments

### Activity Tracking
- Real-time mouse and keyboard activity monitoring
- Periodic screenshot capture (configurable intervals)
- Application and tab title tracking
- Automatic sleep/break detection based on inactivity

### Productivity Scoring
- Work done scoring based on activity levels
- Distraction flag counting
- Productivity score calculation with penalties
- Daily, weekly, and monthly reporting

### Data Management & Cleanup
- **Automatic Data Cleanup**: Daily cleanup of old screenshots and data after report generation
- **Daily Report Generation**: Comprehensive daily reports with productivity analysis and recommendations
- **Data Retention**: Configurable retention period (default 1 day) for screenshots and raw activity data
- **Report Storage**: Permanent storage of daily reports in JSON and CSV formats

### Mobile & Email Integration
- **Mobile API**: RESTful endpoints for mobile app integration
- **Email Reports**: Automated daily, weekly, and monthly email reports
- **Mobile Dashboard**: API endpoints for employee daily reports, leaderboards, and summaries
- **Email Scheduling**: Configurable email report timing and automation

### Database Models
- **Employee**: User account information with names and departments
- **ActivityLog**: Individual activity entries with timestamps
- **DailyReport**: Aggregated daily productivity metrics with detailed analysis
- **Configuration**: System-wide settings including cleanup and email preferences

### Admin Panel
- Founder-only access to system configuration
- Employee management and monitoring with real names
- Global settings modification including cleanup automation
- Email notification configuration and manual report sending
- Quick action buttons for data cleanup and report generation

## Data Flow

1. **Activity Capture**: Client-side tracker (`track_activity.py`) monitors user activity
2. **Data Transmission**: Activity data sent to Flask server via HTTP requests
3. **Data Processing**: Server processes and stores activity in database
4. **Report Generation**: Daily reports calculated and stored
5. **Dashboard Display**: Web interface displays real-time and historical data
6. **Email Reports**: Automated email reports sent to founder

## External Dependencies

### Python Packages
- Flask ecosystem (Flask, SQLAlchemy, Werkzeug)
- Image processing (PIL/Pillow)
- System monitoring (psutil)
- Input monitoring (pynput)
- Windows API (win32gui, win32process)
- Email functionality (smtplib)
- Task scheduling (schedule)

### Frontend Libraries
- Bootstrap 5 for responsive design
- Font Awesome for icons
- Chart.js for data visualization

### Email Integration
- SMTP configuration for automated reports
- Support for Gmail and other SMTP providers
- Environment variable configuration for credentials

## Deployment Strategy

### Environment Configuration
- Environment variables for database URL, email credentials, and session secrets
- Configurable via `.env` file or system environment
- Default SQLite database for development

### File Structure
- Static assets served by Flask
- Screenshot storage in dedicated directory
- Data files (JSON) for configuration and user management
- Template files for web interface

### Initialization
- Database initialization script (`init_db.py`)
- Default user creation (founder and sample employees)
- Directory structure creation on startup

### Production Considerations
- ProxyFix middleware for proper header handling
- Database connection pooling and health checks
- Automatic cleanup of old screenshots
- Email notification system for monitoring

The system is designed to be easily deployable on platforms like Replit with minimal configuration required, while supporting more robust database solutions like PostgreSQL for production environments.