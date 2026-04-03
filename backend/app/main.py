"""FastAPI application entry point."""

from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import close_db, init_db
from app.core.logging import setup_logging
from app.features.auth.router import router as auth_router
from app.features.content_generation.router import router as generation_router
from app.features.posting.router import router as posting_router
from app.features.style_learning.router import router as style_router
from app.features.trend_monitoring.router import router as trends_router
from app.features.tweets.router import router as tweets_router
from app.features.user_config.router import router as config_router

# Setup logging
setup_logging()
logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("application_starting", environment=settings.environment)
    await init_db()
    logger.info("database_initialized")

    yield

    # Shutdown
    logger.info("application_shutting_down")
    await close_db()
    logger.info("database_connections_closed")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.api_version,
    description="AI-powered Twitter agent for automated content generation and posting",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return JSONResponse(
        content={
            "status": "healthy",
            "environment": settings.environment,
            "version": settings.api_version,
        }
    )


# Include routers
app.include_router(auth_router, prefix=f"/{settings.api_version}")
app.include_router(config_router, prefix=f"/{settings.api_version}")
app.include_router(tweets_router, prefix=f"/{settings.api_version}")
app.include_router(style_router, prefix=f"/{settings.api_version}")
app.include_router(generation_router, prefix=f"/{settings.api_version}")
app.include_router(trends_router, prefix=f"/{settings.api_version}")
app.include_router(posting_router, prefix=f"/{settings.api_version}")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return JSONResponse(
        content={
            "message": "XTwin Agent API",
            "version": settings.api_version,
            "docs": f"/{settings.api_version}/docs" if settings.debug else None,
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info",
    )
