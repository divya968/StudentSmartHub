# Student Smart Hub

## Project Overview
Student Smart Hub is a web-based student management and study assistance application developed using Python and Django.

The main purpose of this project is to help students organize their study activities, manage notes, track daily goals and maintain previous year question papers (PYQs) in one place.

**Live demo:** https://studentsmarthub.onrender.com

## Screenshots

_Screens show demo data._

### Login

<img width="1366" height="820" alt="login" src="https://github.com/user-attachments/assets/b6e110d0-528f-43e1-8b9a-f75a45b47691" />

### Dashboard

<img width="1366" height="820" alt="dashboard" src="https://github.com/user-attachments/assets/b15826c4-8ad2-4d62-be7a-911076b51afa" />

### Study Planner

<img width="1366" height="820" alt="planner" src="https://github.com/user-attachments/assets/879adf11-7a69-41d7-99bc-789d860b00a5" />

### Notes Manager

<img width="1366" height="820" alt="notes" src="https://github.com/user-attachments/assets/7cc6bfb2-0f92-4095-b471-5b6571c813a6" />

### PYQ Management

<img width="1366" height="820" alt="pyq" src="https://github.com/user-attachments/assets/dbedfdb8-308a-4b3b-a227-048c220ae067" />

## Features

1. **User Authentication**
   - Student Registration
   - Login and Logout

2. **Student Dashboard**
   - Personalized Dashboard
   - Study Statistics
   - Progress Overview

3. **Profile Management**
   - View Profile
   - Update Student Details

4. **Notes Manager**
   - Add, Edit and Delete Notes
   - Search Notes
   - Mark Important Notes
   - Upload Attachments

5. **Study Planner**
   - Create and Manage Study Tasks
   - Set Task Priority
   - Track Task Completion

6. **Study Goals**
   - Set Daily Study Hour Targets
   - Set Daily Task Targets
   - Track Study Progress

7. **Study Streak Tracker**
   - Daily Study Check-in
   - Current Streak
   - Longest Streak

8. **PYQ Management**
   - Add, Edit and Delete Questions
   - Search and Filter Questions
   - Identify Repeated Questions
   - PYQ Analytics

9. **PDF Upload and Extraction**
   - Upload Previous Year Question Papers
   - Extract Text from PDF Files
   - Preview Extracted Questions

## What's New in v3

**Look & feel**
- Modern gradient theme with glass sidebar, dark / light mode (remembers your choice), animated counters, toasts and confetti
- Dashboard with weekly study chart, subject doughnut, GitHub-style streak calendar, level card and exam countdown
- Installable as an app on phone / desktop (PWA) with an offline page

**Planning**
- Kanban board (drag & drop) · Monthly calendar of deadlines and exams · Weekly timetable
- Pomodoro Focus Timer that automatically fills today's goal, streak and XP
- Exam countdowns · Syllabus tracker with per-subject progress

**Learning**
- Notes: Markdown toolbar, tags, pin to top, folders by subject, PDF / Markdown export, print view
- Flashcards with flip-card study mode (generate from notes)
- AI Assistant: note summaries, quizzes, exam-topic predictor (from your PYQ data) and a study tutor
- Global search (Ctrl + K)

**Motivation**
- XP, levels, 10 badges, leaderboard and streak freezes

**Accounts & tools**
- Forgot-password by email · profile photo · optional "Continue with Google" · one-click demo account
- Excel / PDF export for tasks, PYQs and exams · daily deadline e-mail reminders

### Optional settings (environment variables)

| Variable | What it enables |
|---|---|
| `ANTHROPIC_API_KEY` (+ optional `ANTHROPIC_MODEL`) | Claude-powered AI answers. Without it the AI page still works in offline mode |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL` | Real password-reset and reminder emails (otherwise printed to the log) |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` (+ optional `GOOGLE_REDIRECT_URI`) | "Continue with Google" button. Redirect URI to register: `https://<your-site>/accounts/google/callback/` |
| `DEMO_MODE=True` | "Try the Demo Account" button on the login page |

### Useful commands

```bash
python manage.py migrate                 # apply the new database tables
python manage.py seed_demo               # create the demo account (add --reset to rebuild)
python manage.py send_reminders          # e-mail due tasks / upcoming exams (run daily, e.g. Render Cron Job)
python manage.py test hub                # run the automated tests
```

## Technologies Used

- Python
- Django
- MySQL
- HTML
- CSS
- Bootstrap
- JavaScript

## Installation and Setup

1. Clone or download the project.
2. Open the project folder in VS Code.
3. Create and activate a virtual environment.
4. Install the required Python packages.
5. Configure MySQL database settings.
6. Run database migrations.
7. Start the Django development server.

## Run Project

```bash
python manage.py migrate
python manage.py runserver
```

Open the following URL in your browser:

http://127.0.0.1:8000/

## Database

The project uses MySQL as its database management system.

Database backup file: `student_smart_hub_backup.sql`

## Project Purpose

This project is developed as an academic minor project to demonstrate web application development using Python and Django.

## Future Scope

- Improved PDF text extraction
