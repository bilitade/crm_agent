"""
Opportunity API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.services.crm_service import CRMService
from app.models.schemas import OpportunityDetail, OpportunitySummary

router = APIRouter(prefix="/opportunities", tags=["Opportunities"])


@router.get("/", response_model=List[OpportunityDetail])
def list_opportunities(
    partner_id: Optional[int] = Query(None, description="Filter by customer ID"),
    active_only: bool = Query(True, description="Show only active opportunities"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    db: Session = Depends(get_db)
):
    """
    List opportunities with optional filtering
    
    - **partner_id**: Filter opportunities for specific customer
    - **active_only**: Show only active opportunities
    - **skip**: Pagination offset
    - **limit**: Maximum results to return
    """
    service = CRMService(db)
    return service.list_opportunities(
        partner_id=partner_id,
        active_only=active_only,
        skip=skip,
        limit=limit
    )


@router.get("/summary", response_model=OpportunitySummary)
def get_opportunity_summary(
    partner_id: Optional[int] = Query(None, description="Get summary for specific customer"),
    db: Session = Depends(get_db)
):
    """
    Get aggregated opportunity statistics
    
    - **partner_id**: Optional - get stats for specific customer
    
    Returns:
    - Count of opportunities by status (open, won, lost)
    - Revenue statistics
    - Win rate
    - Average deal size and sales cycle
    """
    service = CRMService(db)
    return service.get_opportunity_summary(partner_id=partner_id)


@router.get("/{opportunity_id}", response_model=OpportunityDetail)
def get_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information about a specific opportunity
    
    - **opportunity_id**: The opportunity ID
    """
    service = CRMService(db)
    opportunity = service.get_opportunity(opportunity_id)
    
    if not opportunity:
        raise HTTPException(status_code=404, detail=f"Opportunity {opportunity_id} not found")
    
    return opportunity

