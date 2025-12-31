"""
Configuration management for the CRM AI Agent
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database
    DATABASE_URL: str = "postgresql://odoo:oodoPW@localhost:5434/odooDB"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_RELOAD: bool = True
    API_WORKERS: int = 4
    
    # Application
    APP_NAME: str = "TAS Customer Profile Assistant - Cooperative Bank of Oromia"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # LLM Provider
    LLM_PROVIDER: str = "openai"  # openai, anthropic, ollama
    
    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    
    # Anthropic
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-3-5-sonnet-20241022"
    
    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    
    # Security
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:8080"
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = False
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Cache
    CACHE_ENABLED: bool = True
    CACHE_TTL_SECONDS: int = 3600

    # LangChain
    LANGCHAIN_VERBOSE: bool = False  # Disabled for clean output and speed
    LANGCHAIN_MAX_ITERATIONS: int = 3  # Reduced for faster responses

    # API Key Authentication
    API_KEY_ENABLED: bool = True
    API_KEY_HEADER_NAME: str = "X-API-Key"
    API_KEY: str = ""  # Single API key loaded from environment
    API_KEY_REQUIRED_FOR_ALL_ENDPOINTS: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

