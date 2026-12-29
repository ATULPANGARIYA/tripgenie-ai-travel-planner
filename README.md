# TripGenie – AI Travel Planner

TripGenie is a full-stack AI travel planner built with React, FastAPI, Gemini and a SQL database.

## Features in this starter
- Generate personalised, day-wise itineraries with Gemini.
- Provide destination, duration, budget, travellers and interests.
- Save generated trips in a SQL database.
- View saved trips and delete them.
- Responsive React interface.

## Technology
- Frontend: React + Vite
- Backend: Python + FastAPI
- AI: Google Gemini (`google-genai`)
- Database: SQLite locally; MySQL/TiDB-compatible through SQLAlchemy + PyMySQL
- Deployment target: Vercel (frontend) + Render (backend)

## Run locally on Windows

### 1. Backend
Open PowerShell in the project root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and add your Gemini API key. Local SQLite is used by default, so no SQL server setup is needed for the first test.

Start the API:

```powershell
uvicorn main:app --reload --port 8000
```

Check `http://127.0.0.1:8000/health`.

### 2. Frontend
Open a second terminal at the project root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`.

## Switch to TiDB / MySQL
When your TiDB database is ready, set `DATABASE_URL` in `backend/.env` to the connection string supplied by your database provider. The general SQLAlchemy format is:

```text
mysql+pymysql://USERNAME:PASSWORD@HOST:PORT/DATABASE
```

If the provider requires TLS, use its recommended SSL parameters and certificate configuration. Do not paste credentials into GitHub or share them in chat.

## Deployment notes
- Set the backend environment variables (`GEMINI_API_KEY`, `GEMINI_MODEL`, `DATABASE_URL`, `FRONTEND_ORIGIN`) in your hosting provider.
- Set `VITE_API_URL` in the frontend hosting provider to the deployed backend URL.
- Free hosting tiers may sleep or have usage limits. Check current provider terms before deploying.
- Do not commit `.env` files.

## Current scope
This is the first working full-stack foundation. Authentication, user-specific trip ownership, editing trips, and production deployment configuration can be added as the next development phase.
