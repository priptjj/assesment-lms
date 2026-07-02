from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from app.config import get_settings
from app.database import engine, Base
from app.routers import auth, users, competency, learning, submissions, assessments, analytics, certification

settings = get_settings()

# Create tables
Base.metadata.create_all(bind=engine)

# Create upload directories
os.makedirs(os.path.join(settings.UPLOAD_DIR, "thumbnails"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "contents"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "submission"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "certificates"), exist_ok=True)
os.makedirs(os.path.join(settings.UPLOAD_DIR, "badges"), exist_ok=True)

app = FastAPI(
    title="LMS Assessment Platform",
    description="Learning Management System with Competency-Based Assessment",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:9000",
        "http://localhost:9001",
        "http://localhost:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (uploads)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include all routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(competency.router)
app.include_router(learning.router)
app.include_router(submissions.router)
app.include_router(assessments.router)
app.include_router(analytics.router)
app.include_router(certification.router)


@app.get("/")
def root():
    return {
        "message": "LMS Assessment Platform API",
        "version": "2.0.0",
        "engines": [
            "User Management (peserta/mentor/asesor/admin/sertifikasi)",
            "Competency Engine",
            "Learning Engine",
            "Submission Engine",
            "Adaptive Assessment Engine",
            "Learning Analytics Dashboard",
            "Certification Engine"
        ]
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "database": "postgresql"}
