# Trekking Management Application

A full-stack web application for managing treks, bookings, staff, and users. The platform includes a Flask backend with SQLAlchemy, Flask-Security, Celery, Redis, and a Vue 3 frontend.

## Overview

This app allows:
- Admins to manage users, staff, and treks
- Staff to oversee trek operations and booking details
- Users to browse treks and view their booking history
- Automated email reminders and reporting via Celery tasks

## Tech Stack

### Backend
- Python 3.10+
- Flask
- Flask-SQLAlchemy
- Flask-Security-Too
- Flask-Caching
- Flask-CORS
- Celery
- Redis
- Flask-Mail

### Frontend
- Vue 3
- Vite
- Vue Router

## Project Structure

- backend/ - Flask API and database models
- frontend/ - Vue application
- backend/instance/ - local SQLite database storage

## Prerequisites

Make sure these are installed on your machine:
- Python 3.10 or newer
- Node.js 18+ and npm
- Redis server
- Optional for email testing: Mailpit or another local SMTP catcher

## Getting Started

### 1) Clone the repository

```bash
git clone <your-fork-url>
cd Trekking-Management-Application-V2
```

### 2) Create and activate a Python virtual environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
```

On Windows PowerShell:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3) Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4) Configure environment variables

Copy the example environment file and add your DeepSeek API key for the AI assistant:

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and set `DEEPSEEK_API_KEY`. Never commit `backend/.env`.

### 5) Optional: Start Redis

If Redis is running on `localhost:6379`, Flask uses it for caching and Celery background jobs. If Redis is not installed, the backend falls back to in-memory caching automatically so you can run the app right away.

```bash
redis-server
```

Or with Docker:

```bash
docker run -d --name trek-redis -p 6379:6379 redis:7-alpine
```

### 6) Start the backend

```bash
python app.py
```

The backend will run on:
- http://127.0.0.1:5000

### 6) Start the frontend

Open a new terminal and run:

```bash
cd ../frontend
npm install
npm run dev
```

The frontend will run on:
- http://127.0.0.1:5173

### 7) Optional: start Celery worker

Open another terminal and run:

```bash
cd backend
source venv/bin/activate
celery -A app.celery_app worker --loglevel=info
```

### 8) Optional: run the backend tests

```bash
cd backend
python test_backend.py
```

## Environment Notes

The app uses a local SQLite database stored in the backend instance folder by default. The default admin credentials are:
- Email: admin@trekking.com
- Password: adminpassword

## Email / Task Queue Notes

The project uses Celery with Redis for background tasks and reminders. For local development, Mailpit is a convenient SMTP testing tool.

Example on macOS:

```bash
brew install mailpit
brew services start mailpit
```

Then open the Mailpit web UI at:
- http://127.0.0.1:8025

## Notes for Contributors

- Keep the app logic intact when changing features.
- If you add new Python packages, update backend/requirements.txt.
- If you add new frontend packages, update frontend/package.json.
