"""
Main FastAPI application entry point.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import APP_TITLE, APP_VERSION, APP_DESCRIPTION, CORS_ORIGINS
from app.database import engine, Base
from app.routers import auth, codeforces, leaderboard, comparison, problems

# Import models to ensure they are registered with Base
from app.models import (
    User,
    UserStats,
    CodeForcesVerification,
    Problem,
    BlogPost,
    BlogComment,
    BlogLike,
)
from app.services.leaderboard import process_next_user
from app.database import SessionLocal
import asyncio
import logging

logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    """Root endpoint."""
    return {
        "message": "Welcome to the Syrian Competitive Programming Community API",
        "version": APP_VERSION,
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Include routers
app.include_router(auth.router)
app.include_router(codeforces.router)
app.include_router(leaderboard.router)
app.include_router(comparison.router)
app.include_router(problems.router)


@app.on_event("startup")
def start_background_tasks():
    """Start leaderboard background worker."""
    async def leaderboard_worker():
        while True:
            db = SessionLocal()
            try:
                success, msg = await process_next_user(db)
                logger.debug(f"Leaderboard worker: {msg}")
            except Exception as e:
                logger.error(f"Leaderboard worker error: {e}")
            finally:
                db.close()

            await asyncio.sleep(10)

    asyncio.create_task(leaderboard_worker())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
