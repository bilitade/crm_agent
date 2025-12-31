"""
Simple API Key Authentication Service for TAS Customer Profile Assistant
Validates a single API key loaded from environment variables
"""
from app.config import get_settings


class AuthService:
    """Service for validating the single API key"""

    def __init__(self):
        self.settings = get_settings()

    def validate_api_key(self, api_key: str) -> bool:
        """Validate the API key against the configured key from environment"""
        if not api_key or not self.settings.API_KEY:
            return False

        # Simple string comparison with the configured API key
        return api_key == self.settings.API_KEY
