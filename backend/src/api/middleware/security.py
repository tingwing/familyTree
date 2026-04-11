"""
Security middleware for adding secure headers and security policies
"""

from datetime import datetime
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add security-related HTTP headers to all responses.
    """

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Content Security Policy
        # Restricts sources from which content can be loaded
        csp_directives = [
            "default-src 'self'",
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'",  # Allow inline scripts for development
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: https:",
            "font-src 'self'",
            "connect-src 'self'",
            "media-src 'self'",
            "object-src 'none'",
            "frame-ancestors 'none'",
        ]
        response.headers["Content-Security-Policy"] = "; ".join(csp_directives)

        # X-Frame-Options
        # Prevents clickjacking attacks
        response.headers["X-Frame-Options"] = "DENY"

        # X-Content-Type-Options
        # Prevents MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"

        # X-XSS-Protection
        # Enables XSS protection in browsers
        response.headers["X-XSS-Protection"] = "1; mode=block"

        # Strict-Transport-Security
        # Enforces HTTPS (only in production)
        # TODO: Enable in production
        # response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        # Referrer-Policy
        # Controls how much referrer information is sent
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Permissions-Policy
        # Controls browser features
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        # X-API-Version
        # API version information
        response.headers["X-API-Version"] = "v1"

        # Cache-Control for API responses
        # Prevents caching of sensitive data
        if request.method in ["POST", "PUT", "DELETE", "PATCH"]:
            response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"

        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Simple rate limiting middleware to prevent abuse.
    In production, use a proper rate limiting library like slowapi or fastapi-limiter.
    """

    def __init__(self, app, max_requests: int = 100, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.request_counts = {}

    async def dispatch(self, request: Request, call_next):
        # Get client identifier (IP address)
        client_id = request.client.host if request.client else "unknown"

        # Simple in-memory rate limiting (not production-ready)
        # TODO: Use Redis for distributed rate limiting
        current_time = datetime.utcnow().timestamp()

        if client_id not in self.request_counts:
            self.request_counts[client_id] = {"count": 0, "window_start": current_time}

        request_info = self.request_counts[client_id]

        # Reset window if expired
        if current_time - request_info["window_start"] > self.window_seconds:
            request_info["count"] = 0
            request_info["window_start"] = current_time

        # Check rate limit
        request_info["count"] += 1

        if request_info["count"] > self.max_requests:
            return Response(
                content='{"error": "Rate limit exceeded"}',
                status_code=429,
                headers={
                    "Retry-After": str(self.window_seconds),
                    "Content-Type": "application/json",
                },
            )

        response = await call_next(request)

        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(self.max_requests - request_info["count"])
        response.headers["X-RateLimit-Reset"] = str(int(request_info["window_start"] + self.window_seconds))

        return response
