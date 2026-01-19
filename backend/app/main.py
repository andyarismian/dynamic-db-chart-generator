from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Import routers and services
from app.routers import database, chat
from app.services.redis_manager import redis_manager

# Create FastAPI app
app = FastAPI(
    title="Database to Chart API",
    description="API for dynamic database query visualization with AI-powered chat interface",
    version="1.0.0"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(database.router, prefix="/api/database", tags=["database"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Database to Chart API is running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    llm_enabled = os.getenv("LLM_ENABLED", "false").lower() == "true"
    redis_connected = redis_manager.is_connected()
    
    return {
        "status": "healthy" if redis_connected else "degraded",
        "redis_connected": redis_connected,
        "active_sessions": len(redis_manager.get_all_sessions()) if redis_connected else 0,
        "llm_enabled": llm_enabled,
        "debug": os.getenv("DEBUG", "false").lower() == "true"
    }
