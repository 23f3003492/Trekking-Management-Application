# Treksia - Trekking Management Application

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-3.x-black)
![SQLite](https://img.shields.io/badge/SQLite-Database-green)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-purple)
![Status](https://img.shields.io/badge/Project-Completed-success)

## Overview

Treksia is a Flask-based Trekking Management Application developed to streamline the management of trekking events, participants, and trekking staff.

The system eliminates manual coordination by providing a centralized platform where administrators can manage treks, approve staff registrations, assign trek leaders, monitor bookings, and oversee trekking activities.

The application follows a role-based architecture consisting of:

- **Admin**
- **Trek Staff**
- **Trekkers**

---

## Features

### Admin

- Create, edit, and manage treks
- Approve or reject staff registrations
- Assign staff members to treks
- Monitor bookings and trek statistics
- Manage users and staff accounts
- Blacklist users if required

### Trek Staff

- View assigned treks
- Track participant registrations
- Manage trek-related activities
- Update trek status

### Trekkers

- Register and login
- Browse available treks
- Book trekking slots
- View booking history
- Track upcoming treks

---

## Technology Stack

| Layer | Technology |
|---------|------------|
| Backend | Flask |
| Database | SQLite |
| ORM | SQLAlchemy |
| Frontend | HTML5, CSS3, Bootstrap 5 |
| Authentication | Flask Sessions |
| Password Security | Werkzeug Password Hashing |

---

# Project Structure

```text
Trekking-Management-Application/
│
├── app.py
├── routes.py
├── models.py
├── config.py
├── requirements.txt
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   └── ...
```

---

# Database Schema (ER Diagram)

The application's database is designed around three primary entities:

- Users
- Treks
- Bookings

### ER Diagram

![ER Diagram](https://i.ibb.co/n8z70xf0/Screenshot-2026-07-15-012159.png)

---

# Database Relationships

### User ↔ Trek

- One Staff Member can manage multiple Treks.
- Each Trek can have one assigned Staff Member.

### User ↔ Booking

- One User can create multiple Bookings.

### Trek ↔ Booking

- One Trek can have multiple Bookings.

---

# User Roles

## Administrator

Default Admin Account:

```text
Email    : admin@mail.com
Password : minad123
```

Capabilities:

- Manage all treks
- Approve staff accounts
- Assign staff
- View analytics
- Manage users

---

## Trek Staff

Capabilities:

- View assigned treks
- Track participants
- Manage trek progress

---

## Trekker

Capabilities:

- Register account
- Browse treks
- Book treks
- View booking history

---

# Application Workflow

```text
User Registration
        │
        ▼
Role Selection
(Staff / Trekker)
        │
        ▼
Login
        │
        ▼
Dashboard Access
        │
 ┌──────┼───────┐
 │      │       │
 ▼      ▼       ▼
Admin Staff Trekker
 │      │       │
 ▼      ▼       ▼
Manage Treks  Assigned Treks  Book Treks
```

---

# Wireframes

### Complete Excalidraw Wireframe

🔗 Excalidraw Design:

https://excalidraw.com/#json=F1cAHjb5YTK-kgVoqvfuF,4JcJGmdMkEpqZsFXmcEByg

---

## Login Page Wireframe

![Login Wireframe](https://i.ibb.co/MDN17KWd/Screenshot-2026-07-15-115900.png)

---

## Trekker Dashboard Wireframe

![Trekker Dashboard Wireframe](https://i.ibb.co/HTCKvYdZ/Screenshot-2026-07-15-115930.png)

---

# Core Models

## User

```python
id
name
email
password
phone
role
status
created_at
```

---

## Trek

```python
id
trek_name
location
difficulty
duration
available_slots
total_slots
assigned_staff_id
status
start_date
end_date
```

---

## Booking

```python
id
user_id
trek_id
booking_date
status
```

---

# Installation

### Clone Repository

```bash
git clone https://github.com/23f3003492/Trekking-Management-Application.git

cd Trekking-Management-Application
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

Linux / Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Setup the .env
```bash
FLASK_DEBUG=true
FLASK_APP=app.py 
SQLALCHEMY_DATABASE_URI=sqlite:///trekking.db
SQLALCHEMY_TRACK_MODIFICATIONS=false
SECRET_KEY=8bdcdb3b6e4b434b65457c7a606090bee648d4665460436a1b8acaa380e1837d
```

### Run Application

```bash
python app.py
```


---

# Security Features

- Password Hashing using Werkzeug
- Session-Based Authentication
- Role-Based Authorization
- Access Restriction using Flask Sessions
- Form Validation

---

# Future Enhancements

- Trek Reviews & Ratings
- Payment Gateway Integration
- Email Notifications
- Trek Analytics Dashboard
- Trek Location Maps
- Mobile Responsive Enhancements

---

# Academic Information

**Course:** Modern Application Development I (MAD-I)

**Framework:** Flask

**Database:** SQLite

**Architecture:** Multi-Role Web Application

**Project Type:** Trekking Management System

---

# Author

**Tausifur Rahman**

Treksia – Trekking Management Application

Built using Flask, SQLAlchemy, SQLite, Bootstrap, and Jinja2.
