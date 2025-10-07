EventEase Mobile – Event Booking Platform

Overview
- Cross-platform Flutter app with FastAPI + PostgreSQL backend.
- Core features: event listing, details, JWT auth, single-seat booking, cancel before start, booking ID generation, role-based admin CRUD (API only).

Tech Stack
- Frontend: Flutter (Dart), Provider, http, intl
- Backend: FastAPI, SQLAlchemy, PostgreSQL, JWT

Quick Start (Docker)
1) Prereqs: Docker, Docker Compose
2) Start services:
   - docker compose up --build
3) Initialize tables (first run only):
   - docker compose exec api python -m app.init_db
4) Create an admin user:
   - docker compose exec api python -m app.scripts.create_admin --email admin@example.com --password Admin123!
5) API docs:
   - Swagger UI at http://localhost:8000/docs

Local Backend (without Docker)
1) Python 3.11, PostgreSQL running locally
2) Create DB eventease and set DATABASE_URL env var if needed
3) pip install -r backend/requirements.txt
4) python -m app.init_db (from backend dir)
5) uvicorn app.main:app --reload

Flutter App
1) cd frontend/eventease_mobile
2) flutter pub get
3) Run on device/emulator
4) Configure API base URL in lib/services/api.dart if backend is remote (default: http://10.0.2.2:8000 for Android emulator, http://localhost:8000 for desktop/web)

API Summary
- Auth
  - POST /api/auth/register {email, password}
  - POST /api/auth/login form-data: username, password → bearer token
- Events (auth required; admin for create/update/delete)
  - GET /api/events/
  - GET /api/events/{id}
  - POST /api/events/ (admin)
  - PATCH /api/events/{id} (admin)
  - DELETE /api/events/{id} (admin)
- Bookings (auth required)
  - GET /api/bookings/
  - POST /api/bookings/ {event_id}
  - POST /api/bookings/{booking_id}/cancel

Conventions
- Date format: DD-MMM-YYYY (e.g., 24-Sep-2025)
- Booking ID: BKG-[MMM][YYYY]-[Random3], e.g., BKG-SEP2025-K7X
- Status: Upcoming / Ongoing / Completed

Notes
- Minimal UI for core flow; polish can be added.
- Postman collection at backend/postman/collection.json


