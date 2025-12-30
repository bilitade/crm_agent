"""
FastAPI main application
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import structlog

from app.config import get_settings
from app.database import get_db
from app.services.crm_service import CRMService
from app.models.schemas import CRMStats, MessageResponse
from app.api.endpoints import customers, opportunities, ai_query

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

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    🤖 **Odoo CRM AI Agent** - Intelligent CRM Data Analysis & Summarization
    
    ## Features
    
    * **Customer Management**: Get detailed customer information and statistics
    * **Opportunity Tracking**: Access and analyze CRM opportunities
    * **AI-Powered Summaries**: Generate intelligent insights using LLMs
    * **Natural Language Queries**: Ask questions in plain English using LangChain SQL Agent
    * **Structured Data Access**: Type-safe API with Pydantic models
    
    ## Authentication
    
    Currently running in development mode. Add authentication for production use.
    
    ## Rate Limiting
    
    Configure rate limiting in .env file (currently disabled in dev mode)
    """,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(customers.router, prefix="/api/v1")
app.include_router(opportunities.router, prefix="/api/v1")
app.include_router(ai_query.router, prefix="/api/v1")  # AI Chat Assistant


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

