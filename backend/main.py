import os
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from sqlalchemy import (
    DateTime,
    Integer,
    String,
    Text,
    create_engine,
    desc,
)
from sqlalchemy.engine import URL
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    sessionmaker,
)

from google import genai


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

TIDB_HOST = os.getenv("TIDB_HOST", "")
TIDB_PORT = int(os.getenv("TIDB_PORT", "4000"))
TIDB_USER = os.getenv("TIDB_USER", "")
TIDB_PASSWORD = os.getenv("TIDB_PASSWORD", "")
TIDB_DATABASE = os.getenv("TIDB_DATABASE", "tripgenie")

BASE_DIR = Path(__file__).resolve().parent
CA_CERT_PATH = BASE_DIR / "tidb-ca.pem"

if TIDB_HOST:
    if not all([TIDB_USER, TIDB_PASSWORD]):
        raise RuntimeError("TiDB username or password is missing.")

    if not CA_CERT_PATH.exists():
        raise RuntimeError("TiDB CA certificate not found in backend folder.")

    database_url = URL.create(
        drivername="mysql+pymysql",
        username=TIDB_USER,
        password=TIDB_PASSWORD,
        host=TIDB_HOST,
        port=TIDB_PORT,
        database=TIDB_DATABASE,
    )

    engine = create_engine(
        database_url,
        connect_args={
            "ssl": {
                "ca": str(CA_CERT_PATH),
                "check_hostname": True,
            }
        },
        pool_pre_ping=True,
    )

    print("Database: TiDB Cloud")

else:
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./tripgenie.db"
    )

    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False}
        if DATABASE_URL.startswith("sqlite")
        else {},
        pool_pre_ping=True,
    )

    print("Database: SQLite (Local)")


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    pass


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    destination: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    days: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    budget: Mapped[str] = mapped_column(
        String(80), nullable=False
    )

    travelers: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    interests: Mapped[str] = mapped_column(
        String(500), default=""
    )

    itinerary: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )


# Automatically create the trips table
Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="TripGenie API",
    description="AI-powered travel planner",
    version="1.0.0",
)

allowed_origins = os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:5173,http://127.0.0.1:5173"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in allowed_origins],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class TripRequest(BaseModel):
    destination: str = Field(min_length=2, max_length=150)
    days: int = Field(ge=1, le=30)
    budget: str = Field(min_length=1, max_length=80)
    travelers: int = Field(ge=1, le=20)
    interests: str = Field(default="", max_length=500)


# --------------------------------------------------
# GEMINI AI
# --------------------------------------------------

def generate_itinerary(request: TripRequest) -> str:

    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Gemini API key is missing."
        )

    prompt = f"""
Create a practical travel plan in clear English using the details below.

Destination: {request.destination}
Duration: {request.days} days
Total budget: {request.budget}
Number of travellers: {request.travelers}
Interests: {request.interests or "General sightseeing"}

Return a well-structured itinerary with:

1. A short trip overview.
2. A day-wise plan with morning, afternoon and evening activities.
3. Approximate budget breakdown.
4. Local food suggestions.
5. Practical travel tips.
6. A note that prices and opening hours should be verified.

Be realistic and avoid claiming live availability.
Use readable headings and bullet points.
"""

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        response = client.models.generate_content(
            model=os.getenv(
                "GEMINI_MODEL",
                "gemini-3.5-flash-lite"
            ),
            contents=prompt,
        )

        result = (response.text or "").strip()

        if not result:
            raise ValueError("AI returned an empty response.")

        return result

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AI generation failed: {exc}"
        ) from exc


# --------------------------------------------------
# API ROUTES
# --------------------------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to TripGenie API!"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "TripGenie"
    }


@app.post("/api/trips/generate")
def create_trip(request: TripRequest):

    itinerary = generate_itinerary(request)

    db = SessionLocal()

    try:
        trip = Trip(
            destination=request.destination,
            days=request.days,
            budget=request.budget,
            travelers=request.travelers,
            interests=request.interests,
            itinerary=itinerary,
        )

        db.add(trip)
        db.commit()
        db.refresh(trip)

        return {
            "id": trip.id,
            "destination": trip.destination,
            "days": trip.days,
            "budget": trip.budget,
            "travelers": trip.travelers,
            "interests": trip.interests,
            "itinerary": trip.itinerary,
            "created_at": trip.created_at.isoformat(),
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Could not save trip: {exc}"
        ) from exc

    finally:
        db.close()


@app.get("/api/trips")
def list_trips():

    db = SessionLocal()

    try:
        trips = db.query(Trip).order_by(
            desc(Trip.created_at)
        ).all()

        return [
            {
                "id": trip.id,
                "destination": trip.destination,
                "days": trip.days,
                "budget": trip.budget,
                "travelers": trip.travelers,
                "created_at": trip.created_at.isoformat(),
            }
            for trip in trips
        ]

    finally:
        db.close()


@app.get("/api/trips/{trip_id}")
def get_trip(trip_id: int):

    db = SessionLocal()

    try:
        trip = db.query(Trip).filter(
            Trip.id == trip_id
        ).first()

        if not trip:
            raise HTTPException(
                status_code=404,
                detail="Trip not found."
            )

        return {
            "id": trip.id,
            "destination": trip.destination,
            "days": trip.days,
            "budget": trip.budget,
            "travelers": trip.travelers,
            "interests": trip.interests,
            "itinerary": trip.itinerary,
            "created_at": trip.created_at.isoformat(),
        }

    finally:
        db.close()


@app.delete("/api/trips/{trip_id}")
def delete_trip(trip_id: int):

    db = SessionLocal()

    try:
        trip = db.query(Trip).filter(
            Trip.id == trip_id
        ).first()

        if not trip:
            raise HTTPException(
                status_code=404,
                detail="Trip not found."
            )

        db.delete(trip)
        db.commit()

        return {
            "message": "Trip deleted successfully."
        }

    finally:
        db.close()