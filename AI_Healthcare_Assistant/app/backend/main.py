import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# ── Load secrets.env FIRST so every service module gets the env vars ──────────
import os
from dotenv import load_dotenv
_env_candidates = [
    os.path.join(os.path.dirname(__file__), "..", "..", "config", "secrets.env"),
    os.path.join(os.path.dirname(__file__), "..", "..", "config", ".env"),
]
for _env in _env_candidates:
    if os.path.exists(_env):
        load_dotenv(_env, override=True)
        break

from app.database.database import initialize_database_matrix

from app.backend.routes import (
    disease_routes,
    voice_routes,
    skin_routes,
    emergency_routes,
    reminder_routes,
    chat_routes,
)

app = FastAPI(
    title="Hamro Swasthya AI Backend",
    description="Production-ready REST API matrix supporting rural AI healthcare operations.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔄 Automatically mount and verify local SQLite tables on app load
@app.on_event("startup")
def startup_event():
    initialize_database_matrix()

# Serves generated audio responses regardless of the process working directory.
static_directory = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "static")
)
app.mount("/static", StaticFiles(directory=static_directory), name="static")

# 🔗 Integrated Routers Matching your workspace structural matrix
app.include_router(disease_routes.router, prefix="/api/v1/disease", tags=["Disease Analysis"])
app.include_router(voice_routes.router, prefix="/api/v1/voice", tags=["Voice Consultation"])
app.include_router(skin_routes.router, prefix="/api/v1/skin", tags=["Dermatology Vision"])
app.include_router(emergency_routes.router, prefix="/api/v1/emergency", tags=["Emergency SOS"])

# 🟢 FIXED: Kept singular matching your route file, which maps perfectly to the frontend now!
app.include_router(reminder_routes.router, prefix="/api/v1/reminder", tags=["Medicine Scheduler"])
app.include_router(chat_routes.router,    prefix="/api/v1/chat",     tags=["AI Health Chat"])

@app.get("/")
def root_check():
    return {"status": "online", "message": "Rural Healthcare AI Node Active"}