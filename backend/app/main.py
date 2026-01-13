"""
Main FastAPI application for AI Readiness Assessment
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config.settings import settings
from app.api.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown"""
    # Startup
    print("Starting AI Readiness Assessment API...")
    print(f"Environment: {settings.environment}")
    print(f"CORS Origins: {settings.cors_origins_list}")

    yield

    # Shutdown
    print("Shutting down AI Readiness Assessment API...")


# Create FastAPI app
app = FastAPI(
    title="AI Readiness Assessment API",
    description="Backend API for assessing AI maturity and readiness of companies",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "AI Readiness Assessment API",
        "version": "1.0.0",
        "status": "running"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.is_development
    )
