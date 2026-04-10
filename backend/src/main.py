"""
Main FastAPI application
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.src.api.v1 import (
    auth_router,
    family_trees_router,
    members_router,
    exports_router,
    family_history_router,
    visualizations_router,
    join_requests_router,
    permissions_router,
    health_router,
)
from backend.src.api.middleware.security import (
    SecurityHeadersMiddleware,
    RateLimitMiddleware,
)


# Create FastAPI application
app = FastAPI(
    title="Family Tree API",
    description="Multi-family genealogy SaaS platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# Add CORS middleware (TODO: Configure origins properly)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add security headers middleware
app.add_middleware(SecurityHeadersMiddleware)


# Add rate limiting (simple version, TODO: use Redis for production)
app.add_middleware(RateLimitMiddleware, max_requests=100, window_seconds=60)


# Include all API routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(family_trees_router, prefix="/api/v1")
app.include_router(members_router, prefix="/api/v1")
app.include_router(exports_router, prefix="/api/v1")
app.include_router(family_history_router, prefix="/api/v1")
app.include_router(visualizations_router, prefix="/api/v1")
app.include_router(join_requests_router, prefix="/api/v1")
app.include_router(permissions_router, prefix="/api/v1")
app.include_router(health_router)


# Startup event
@app.on_event("startup")
async def startup_event():
    """
    Run application startup tasks.
    """
    # TODO: Initialize database connections
    # TODO: Initialize Redis cache
    # TODO: Load configuration
    # TODO: Initialize logging
    pass


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """
    Run application shutdown tasks.
    """
    # TODO: Close database connections
    # TODO: Close Redis connections
    # TODO: Flush logs
    pass


# Root endpoint
@app.get("/")
async def root():
    """
    Root endpoint with API information.
    """
    return {
        "name": "Family Tree API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "readiness": "/health/readiness",
        "liveness": "/health/live",
    }


# Exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """
    Handle ValueError exceptions.
    """
    return {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": str(exc),
            "category": "VALIDATION",
        },
    }


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general exceptions.
    """
    return {
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An internal error occurred",
            "category": "SYSTEM",
            "details": str(exc) if app.debug else None,
        },
    }


# Context manager for database sessions
@asynccontextmanager
async def get_db_session():
    """
    Context manager for database sessions.
    TODO: Implement proper database session management.
    """
    # TODO: Return database session
    yield None


# Export app
__all__ = ["app"]
