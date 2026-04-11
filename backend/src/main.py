"""
Main FastAPI application
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.api.v1 import (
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
from src.api.middleware.security import (
    SecurityHeadersMiddleware,
    RateLimitMiddleware,
)
from src.config.settings import settings

# Module-level Redis client for proper lifecycle management
_redis_client = None

# Create FastAPI application
app = FastAPI(
    title="Family Tree API",
    description="Multi-family genealogy SaaS platform API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add security headers middleware
app.add_middleware(SecurityHeadersMiddleware)


# Add rate limiting (simple version, TODO: use Redis for production)
app.add_middleware(RateLimitMiddleware, max_requests=100, window_seconds=60)


# Include all API routers
app.include_router(auth_router)
app.include_router(family_trees_router)
app.include_router(members_router)
app.include_router(exports_router)
app.include_router(family_history_router)
app.include_router(visualizations_router)
app.include_router(join_requests_router)
app.include_router(permissions_router)
app.include_router(health_router)


# Startup event
@app.on_event("startup")
async def startup_event():
    """
    Run application startup tasks.
    """
    # Initialize database connections
    from src.db.connection import check_connection

    # Check database connection
    if not check_connection():
        print("WARNING: Database connection failed")

    # Initialize Redis cache
    global _redis_client
    try:
        import redis
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
        _redis_client.ping()
        print("Redis connection successful")
    except Exception as e:
        print(f"WARNING: Redis connection failed: {e}")

    print(f"Environment: {settings.environment}")
    print(f"Debug mode: {settings.debug}")

    # Initialize logging
    print("Application startup completed")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """
    Run application shutdown tasks.
    """
    # Close database connections
    from src.db.connection import close_all_connections

    # Close Redis connection
    global _redis_client
    try:
        if _redis_client is not None:
            _redis_client.close()
            _redis_client = None
            print("Redis connection closed")
    except Exception as e:
        print(f"WARNING: Redis close failed: {e}")

    # Flush logs
    print("Application shutdown completed")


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
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": str(exc),
                "category": "VALIDATION",
            },
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general exceptions.
    """
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An internal error occurred",
                "category": "SYSTEM",
                "details": str(exc) if settings.debug else None,
            },
        },
    )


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
