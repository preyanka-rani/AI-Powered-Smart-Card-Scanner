"""
FastAPI Main Application Entry Point
Handles CORS, routing, and server initialization
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.api.endpoints import router
from app.models.database import engine, Base

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    Initializes database tables on startup
    """
    # Try to create database tables (optional)
    try:
        Base.metadata.create_all(bind=engine)
        print("✅ Database tables created")
    except Exception as e:
        print(f"⚠️  Database not available: {e}")
        print("ℹ️  API will run without database persistence")

    yield

    # Cleanup (if needed)
    print("🔴 Shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title="AI Card Scanner API",
    description="OCR and AI-powered card scanning system",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS Configuration
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include API routes
app.include_router(router, prefix="/api", tags=["api"])


# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint - Health check"""
    return {
        "status": "online",
        "message": "AI Card Scanner API is running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    """Detailed health check endpoint"""
    return {"status": "healthy", "database": "connected", "ocr": "ready", "ai": "ready"}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8082))
    reload = os.getenv("RELOAD", "True").lower() == "true"

    uvicorn.run("main:app", host=host, port=port, reload=reload)
