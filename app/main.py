"""
FastAPI main application
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
import structlog

from app.config import get_settings
from app.database import get_db
from app.services.crm_service import CRMService
from app.models.schemas import CRMStats, MessageResponse
from app.api.v1.endpoints import contacts, opportunities, assistant
from app.middleware.auth import APIKeyAuthMiddleware

# Initialize settings
settings = get_settings()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# API Key security scheme for OpenAPI documentation
api_key_header = APIKeyHeader(name="X-API-Key", description="API Key for authentication", auto_error=False)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    🏦 **TAS Customer Profile Assistant - Cooperative Bank of Oromia**

    Intelligent Target Account Selling (TAS) assistant for customer profiling, relationship management, and account acquisition strategies.

    ## Features

    * **Customer Profiling**: Analyze customer demographics, behavior, and banking potential
    * **Target Account Selling**: Identify high-value prospects and account opportunities
    * **Relationship Management**: Track customer engagement and account utilization
    * **AI-Powered Insights**: Generate intelligent customer insights using LLMs
    * **Natural Language Queries**: Ask questions in plain English about customers and accounts
    * **Conversational AI**: Chat naturally about TAS strategies and customer acquisition
    * **Structured Data Access**: Type-safe API with Pydantic models

    ## TAS Focus Areas

    * Business account acquisition and growth
    * Customer segmentation by industry and sector
    * High-value target account identification
    * Customer relationship deepening
    * Account utilization optimization
    * Market expansion strategies

    ## Authentication

    **API Key Required**: All endpoints require a valid API key in the request header.

    **Header**: `X-API-Key: your-api-key-here`

    **Configuration**: Set the `API_KEY` environment variable to your chosen API key.

    **Security**: Single API key validation from environment variables.

    ## Rate Limiting

    Configure rate limiting in .env file (currently disabled in dev mode)
    """,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure security schemes for OpenAPI documentation
from fastapi.openapi.utils import get_openapi
from fastapi.openapi.models import SecurityScheme

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "Enter your API key here"
        }
    }
    openapi_schema["security"] = [{"ApiKeyAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*", settings.API_KEY_HEADER_NAME],
)

# Configure API Key Authentication Middleware
app.add_middleware(APIKeyAuthMiddleware)

# Include routers
app.include_router(contacts.router, prefix="/api/v1")
app.include_router(opportunities.router, prefix="/api/v1")
app.include_router(assistant.router, prefix="/api/v1")  # AI Assistant


# ==================== Root Endpoints ====================

@app.get("/", response_model=MessageResponse)
def root():
    """API root endpoint"""
    return MessageResponse(
        message=f"Welcome to {settings.APP_NAME} v{settings.APP_VERSION}",
        status="running"
    )


@app.get("/health", response_model=MessageResponse)
def health_check():
    """Health check endpoint"""
    return MessageResponse(
        message="Service is healthy",
        status="ok"
    )


@app.get("/api/v1/stats", response_model=CRMStats, tags=["Statistics"])
def get_crm_statistics(db: Session = Depends(get_db)):
    """
    Get overall CRM statistics
    
    Returns comprehensive metrics including:
    - Customer counts
    - Opportunity statistics
    - Pipeline value
    - Win rates
    - Average deal sizes
    """
    service = CRMService(db)
    return service.get_crm_stats()


# ==================== Startup/Shutdown Events ====================

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Odoo CRM AI Agent", version=settings.APP_VERSION)
    
    # Test database connection
    try:
        from app.database import engine
        with engine.connect() as conn:
            logger.info("Database connection successful")
    except Exception as e:
        logger.error("Database connection failed", error=str(e))
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down Odoo CRM AI Agent")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD
    )

