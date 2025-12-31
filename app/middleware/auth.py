"""
Authentication middleware for API key validation
"""
from fastapi import Request, HTTPException, Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config import get_settings
from app.database import get_db
from app.services.auth_service import AuthService


class APIKeyAuthMiddleware(BaseHTTPMiddleware):
    """Middleware for API key authentication"""

    def __init__(self, app, exclude_paths: list = None):
        super().__init__(app)
        self.settings = get_settings()
        self.exclude_paths = exclude_paths or ["/docs", "/redoc", "/openapi.json", "/health"]
        self.api_key_header = APIKeyHeader(name=self.settings.API_KEY_HEADER_NAME, auto_error=False)

    async def dispatch(self, request: Request, call_next):
        # Allow OPTIONS requests (CORS preflight) without authentication
        if request.method == "OPTIONS":
            return await call_next(request)
        
        # Skip authentication for excluded paths
        if any(request.url.path.startswith(path) for path in self.exclude_paths):
            return await call_next(request)

        # Skip if API key auth is disabled
        if not self.settings.API_KEY_ENABLED:
            return await call_next(request)

        # Get API key from header
        api_key = request.headers.get(self.settings.API_KEY_HEADER_NAME)

        if not api_key:
            return JSONResponse(
                status_code=401,
                content={
                    "error": "API Key Required",
                    "detail": f"Missing {self.settings.API_KEY_HEADER_NAME} header",
                    "status": "error"
                }
            )

        # Validate API key
        auth_service = AuthService()
        if not auth_service.validate_api_key(api_key):
            return JSONResponse(
                status_code=401,
                content={
                    "error": "Invalid API Key",
                    "detail": "The provided API key is invalid",
                    "status": "error"
                }
            )

        # Proceed with request
        response = await call_next(request)
        return response


def get_api_key_dependency():
    """Dependency for optional API key validation in specific endpoints"""
    def api_key_validator(api_key: str = Depends(APIKeyHeader(name=get_settings().API_KEY_HEADER_NAME, auto_error=False))):
        if not api_key:
            raise HTTPException(
                status_code=401,
                detail=f"Missing {get_settings().API_KEY_HEADER_NAME} header"
            )

        auth_service = AuthService()
        if not auth_service.validate_api_key(api_key):
            raise HTTPException(
                status_code=401,
                detail="Invalid API key"
            )

        return api_key

    return api_key_validator
