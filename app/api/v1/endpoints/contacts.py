"""
Contact/Partner API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.services.crm_service import CRMService
from app.models.schemas import PartnerDetail, PartnerDetailTAS

router = APIRouter(prefix="/contacts", tags=["Contacts"])


@router.get("/", response_model=List[PartnerDetail])
def list_contact_basics(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    active_only: bool = Query(True, description="Filter only active customers"),
    search: Optional[str] = Query(None, description="Search by name or email"),
    db: Session = Depends(get_db)
):
    """
    List contacts with basic contact information

    Returns essential contact details including:
    - Contact information (name, email, phone)
    - Address details
    - Business information
    - Contact status and type

    Use this endpoint for quick contact lookups and basic CRM operations.

    - **skip**: Pagination offset
    - **limit**: Maximum results to return (up to 1000)
    - **active_only**: Show only active contacts
    - **search**: Search by contact name or email
    """
    service = CRMService(db)
    return service.list_customers(skip=skip, limit=limit, active_only=active_only, search=search)






@router.get("/{partner_id}/profile", response_model=PartnerDetailTAS)
def get_contact_profile(partner_id: int, db: Session = Depends(get_db)):
    """
    Get complete contact profile with full details

    Returns comprehensive contact information including:
    - Basic contact and address information
    - Personal profile (age, education, marital status, dependents, etc.)
    - Employment details and income information
    - Business profile (registration, turnover, employees, industry, etc.)
    - Competitive intelligence and business challenges
    - Current banking relationships and service preferences
    - Decision-making authority and sales qualification data

    Essential for TAS teams performing account research and relationship building.

    - **partner_id**: Unique contact identifier
    """
    service = CRMService(db)
    customer = service.get_customer_tas(partner_id)

    if not customer:
        raise HTTPException(status_code=404, detail=f"Contact {partner_id} not found")

    return customer





