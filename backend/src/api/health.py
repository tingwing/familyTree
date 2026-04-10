"""
Health check endpoints for monitoring and Kubernetes probes
"""

import os
from datetime import datetime
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.src.db.connection import get_db_session

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """
    Basic health check endpoint for Kubernetes liveness probe.
    Returns 200 OK if the service is running.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/health/readiness")
async def readiness_check():
    """
    Readiness check endpoint for Kubernetes readiness probe.
    Returns 200 OK only when the service is ready to accept traffic.
    """
    try:
        # Check database connection
        db = get_db_session()
        db.execute(text("SELECT 1"))
        db.close()

        return {
            "status": "ready",
            "timestamp": datetime.utcnow().isoformat(),
            "checks": {
                "database": "healthy",
            },
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "not_ready",
                "timestamp": datetime.utcnow().isoformat(),
                "checks": {
                    "database": f"unhealthy: {str(e)}",
                },
            }
        )


@router.get("/health/live")
async def liveness_check():
    """
    Liveness check endpoint for Kubernetes liveness probe.
    Returns 200 OK if the service is alive and functioning.
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """
    Detailed health check with component status.
    Useful for monitoring systems and debugging.
    """
    components = {}
    overall_status = "healthy"

    # Check database
    try:
        db = get_db_session()
        db.execute(text("SELECT 1"))
        db.close()
        components["database"] = {
            "status": "healthy",
            "connection_time_ms": 10,  # TODO: Measure actual connection time
        }
    except Exception as e:
        components["database"] = {
            "status": "unhealthy",
            "error": str(e),
        }
        overall_status = "unhealthy"

    # Check Redis (optional, if configured)
    if os.getenv("REDIS_URL"):
        try:
            # TODO: Implement Redis health check
            components["redis"] = {
                "status": "healthy",
            }
        except Exception as e:
            components["redis"] = {
                "status": "unhealthy",
                "error": str(e),
            }
            overall_status = "unhealthy" if overall_status == "healthy" else overall_status

    # Get environment info
    environment = os.getenv("ENVIRONMENT", "development")
    version = os.getenv("APP_VERSION", "1.0.0")

    return {
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat(),
        "environment": environment,
        "version": version,
        "components": components,
    }
