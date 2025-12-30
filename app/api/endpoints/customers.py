"""
Customer/Partner API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.services.crm_service import CRMService
from app.services.ai_service import get_ai_service
from app.models.schemas import (
    PartnerDetail, PartnerSummary, AISummaryRequest, AISummaryResponse
)

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("/", response_model=List[PartnerDetail])
def list_customers(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    active_only: bool = Query(True, description="Filter only active customers"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    db: Session = Depends(get_db)
):
    """
    List all customers with optional filtering
    
    - **skip**: Pagination offset
    - **limit**: Maximum results to return
    - **active_only**: Show only active customers
    - **search**: Search term for name/email
    """
    service = CRMService(db)
    return service.list_customers(skip=skip, limit=limit, active_only=active_only, search=search)


@router.get("/{partner_id}", response_model=PartnerDetail)
def get_customer(partner_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific customer
    
    - **partner_id**: The customer ID
    """
    service = CRMService(db)
    customer = service.get_customer(partner_id)
    
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer {partner_id} not found")
    
    return customer


@router.get("/{partner_id}/summary", response_model=PartnerSummary)
def get_customer_summary(partner_id: int, db: Session = Depends(get_db)):
    """
    Get comprehensive summary with opportunity statistics for a customer
    
    - **partner_id**: The customer ID
    
    Returns aggregated data including:
    - Total, open, won, and lost opportunities
    - Revenue statistics
    - Activity timeline
    """
    service = CRMService(db)
    summary = service.get_customer_summary(partner_id)
    
    if not summary:
        raise HTTPException(status_code=404, detail=f"Customer {partner_id} not found")
    
    return summary


@router.post("/{partner_id}/ai-summary", response_model=AISummaryResponse)
async def get_ai_customer_summary(
    partner_id: int,
    request: AISummaryRequest,
    db: Session = Depends(get_db)
):
    """
    Generate AI-powered intelligent summary for a customer
    
    - **partner_id**: The customer ID
    - **include_opportunities**: Include opportunity details in analysis
    - **style**: Summary style (professional, detailed, brief)
    
    Uses LLM to generate natural language insights and recommendations
    """
    service = CRMService(db)
    ai_service = get_ai_service()
    
    # Get customer data
    summary = service.get_customer_summary(partner_id)
    if not summary:
        raise HTTPException(status_code=404, detail=f"Customer {partner_id} not found")
    
    # Get opportunities
    opportunities = []
    if request.include_opportunities:
        opportunities = service.list_opportunities(partner_id=partner_id, active_only=False)
    
    # Generate AI summary
    ai_summary = await ai_service.generate_customer_summary(
        partner_summary=summary,
        opportunities=opportunities,
        style=request.style
    )
    
    return ai_summary

