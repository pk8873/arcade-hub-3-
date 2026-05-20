"""Arcade Hub backend - FastAPI entry point.

Run locally:
    uvicorn main:app --reload --port 8000

Render / Docker uses the same entry point via the Procfile / Dockerfile.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routers import auth_router, wallet_router, games_router, admin_router, health_router, play_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    from app.services.admin_bootstrap import bootstrap_admin
    bootstrap_admin()
    yield


app = FastAPI(
    title="Arcade Hub API",
    version="1.0.0",
    description="Backend for the Arcade Hub web app (auth, wallet, games, leaderboard, admin).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router.router)
app.include_router(auth_router.router, prefix="/api/auth", tags=["auth"])
app.include_router(wallet_router.router, prefix="/api/wallet", tags=["wallet"])
app.include_router(play_router.router, prefix="/api/games", tags=["games"])
app.include_router(admin_router.router, prefix="/api/admin", tags=["admin"])


@app.get("/")
def root():
    return {
        "name": "Arcade Hub API",
        "version": "1.0.0",
        "docs": "/docs",
    }
