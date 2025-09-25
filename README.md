## Alerting & Notification Platform

A comprehensive Django-based alerting and notification system that enables organizations to send timely alerts to teams with configurable visibility, reminder logic, and user preferences.

## Features

### Admin Capabilities

✅ Create unlimited alerts with customizable severity levels

✅ Configure visibility (Organization-wide, Team-specific, User-specific)

✅ Set start/expiry times for alerts

✅ Enable/disable reminder functionality

✅ Comprehensive analytics dashboard

✅ Archive and update existing alerts

### User Capabilities

✅ Receive targeted alerts based on visibility rules

✅ Snooze alerts for the current day

✅ Mark alerts as read/unread

✅ In-app notification delivery

✅ Personalized alert dashboard

### Technical Features

✅ Clean OOP design with design patterns

✅ Strategy Pattern for notification channels

✅ Observer Pattern for user subscriptions

✅ State Pattern for snooze management

✅ Modular and extensible architecture

✅ RESTful API endpoints

### 🛠️ Installation & Setup

#### Prerequisites

1. Clone Repository
   
   ```git clone https://github.com/rishee10/Alerting-Notification-Platform.git```

   ```cd Alerting-Notification-Platform```
   
2. Create Virtual Environment

   ```python -m venv venv```

   Activate it:
   
   ```venv\Scripts\activate```

3. Install Dependencies
   
   ```pip install -r requirements.txt```

4. Run Migrations
   
 ```python manage.py makemigrations```
 
 ```python manage.py migrate```

5. Create Superuser
   
 ```python manage.py createsuperuser```

6. Start Server
   
 ```python manage.py runserver```

### 📊 API Endpoints

Admin Endpoints (Require Admin Privileges)

Method	Endpoint	Description

GET/POST	/api/alerts/	List/Create alerts

GET/PUT/PATCH	/api/alerts/{id}/	Retrieve/Update alert

GET	/api/alerts/analytics/	System analytics

DELETE	/api/alerts/{id}/	Archive alert

### 👥 User Management

Creating Users and Teams

Access Django Admin at /admin/

Create Teams first (Engineering, Marketing, etc.)

Create Users and assign them to teams

Mark users as admins via UserProfile

### Testing the System

Create users and teams via admin

Create alerts with different visibility scopes

Test reminder system: python manage.py send_reminders

Verify user-specific alert delivery

Test snooze functionality






   
   

