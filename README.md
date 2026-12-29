# TripGenie – AI Travel Planner

TripGenie is a full-stack AI-powered travel planning application that generates personalized, day-wise travel itineraries based on destination, duration, budget, number of travellers, and interests.

Users can generate travel plans using Google Gemini, save their journeys to a cloud SQL database, and access or delete their saved trips.

## Live Demo

- **Frontend:** https://tripgenie-ai-travel-planner.vercel.app/
- **Backend API:** https://tripgenie-ai-travel-planner.onrender.com/
- **API Health Check:** https://tripgenie-ai-travel-planner.onrender.com/health

## Features

- AI-powered personalized travel itinerary generation.
- Destination-based trip planning.
- Customizable travel duration and budget.
- Number of travellers selection.
- Interest-based recommendations.
- Day-wise travel plans and suggestions.
- Save generated journeys to a SQL database.
- View previously saved journeys.
- Delete saved trips.
- Responsive user interface.
- Cloud deployment with frontend and backend hosted separately.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| AI Integration | Google Gemini API |
| Database | TiDB Cloud (MySQL-compatible) |
| ORM | SQLAlchemy |
| Database Driver | PyMySQL |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |
| Version Control | Git and GitHub |

## Application Architecture

1. User enters travel preferences through the React frontend.
2. Frontend sends the request to the FastAPI backend.
3. Backend communicates with Google Gemini to generate the itinerary.
4. Generated travel plans are returned to the frontend.
5. Users can save their journeys in the TiDB Cloud SQL database.
6. Saved journeys can be retrieved or deleted through the backend API.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | API health check |
| POST | `/api/trips/generate` | Generate an AI travel itinerary |
| GET | `/api/trips` | Retrieve saved trips |
| GET | `/api/trips/{trip_id}` | Retrieve a specific trip |
| DELETE | `/api/trips/{trip_id}` | Delete a saved trip |

## Project Structure

```text
tripgenie-ai-travel-planner/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── style.css
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

## Run Locally on Windows

### Prerequisites

- Python
- Node.js and npm
- Google Gemini API key
- TiDB Cloud account (for cloud database configuration)

### 1. Clone the Repository

```powershell
git clone https://github.com/ATULPANGARIYA/tripgenie-ai-travel-planner.git
cd tripgenie-ai-travel-planner
```

### 2. Set Up the Backend

```powershell
cd backend
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create the environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required environment variables in `backend/.env`.

Start the backend:

```powershell
uvicorn main:app --reload --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Set Up the Frontend

Open a second PowerShell terminal:

```powershell
cd frontend
npm install
```

Create the frontend environment file:

```powershell
Copy-Item .env.example .env
```

Configure the backend URL in `frontend/.env`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```powershell
npm run dev
```

Open:

```text
http://localhost:5173
```

## Environment Variables

### Backend

Configure these variables in `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

TIDB_HOST=your_tidb_host
TIDB_PORT=4000
TIDB_USER=your_tidb_username
TIDB_PASSWORD=your_tidb_password
TIDB_DATABASE=tripgenie

FRONTEND_ORIGIN=http://localhost:5173
```

The TiDB connection also requires the appropriate CA certificate file (`tidb-ca.pem`) in the backend directory.

For local development, the application can use its SQLite fallback when TiDB is not configured.

### Frontend

```env
VITE_API_URL=http://127.0.0.1:8000
```

Use the deployed backend URL for production.

**Important:** Never upload `.env` files, API keys, database passwords, or certificate files to GitHub.

## Deployment

The application is deployed using:

- **Frontend:** Vercel
- **Backend:** Render
- **Cloud Database:** TiDB Cloud
- **AI Service:** Google Gemini API

The frontend communicates with the deployed FastAPI backend using the `VITE_API_URL` environment variable.

The backend uses environment variables for Gemini API access, TiDB database connectivity, and frontend CORS configuration.

Note: Render's free hosting tier may spin down after inactivity, which can cause a delay on the first request.

## Future Improvements

- User authentication and individual trip ownership.
- Edit and update saved journeys.
- Interactive maps and route suggestions.
- More detailed travel recommendations.
- Additional AI-powered travel features.

## Author

**Atul Pangariya**

GitHub: https://github.com/ATULPANGARIYA
