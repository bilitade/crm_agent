"""
Pydantic schemas for API request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal


# ==================== Customer/Partner Schemas ====================

class PartnerBase(BaseModel):
    """Base partner schema"""
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    mobile: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None


class PartnerDetail(PartnerBase):
    """Detailed partner information"""
    id: int
    complete_name: Optional[str] = None
    
    # Address
    street: Optional[str] = None
    street2: Optional[str] = None
    zip: Optional[str] = None
    state: Optional[str] = None
    
    # Business
    website: Optional[str] = None
    vat: Optional[str] = None
    ref: Optional[str] = None
    function: Optional[str] = None
    
    # Status
    is_company: Optional[bool] = False
    active: Optional[bool] = True
    customer_rank: Optional[int] = 0
    supplier_rank: Optional[int] = 0
    
    # Metadata
    create_date: Optional[datetime] = None
    write_date: Optional[datetime] = None
    
    comment: Optional[str] = None
    
    class Config:
        from_attributes = True


class PartnerSummary(BaseModel):
    """Summary statistics for a partner"""
    partner_id: int
    partner_name: str
    email: Optional[str]
    phone: Optional[str]
    
    # Opportunity Statistics
    total_opportunities: int
    open_opportunities: int
    won_opportunities: int
    lost_opportunities: int
    
    # Revenue
    total_expected_revenue: Decimal
    total_won_revenue: Decimal
    average_deal_size: Decimal
    
    # Timeline
    first_contact_date: Optional[datetime]
    last_activity_date: Optional[datetime]
    
    # Status
    is_active: bool


# ==================== Opportunity/Lead Schemas ====================

class OpportunityBase(BaseModel):
    """Base opportunity schema"""
    name: str
    type: str  # 'lead' or 'opportunity'
    partner_name: Optional[str] = None
    expected_revenue: Optional[Decimal] = None
    probability: Optional[Decimal] = None


class OpportunityDetail(OpportunityBase):
    """Detailed opportunity information"""
    id: int
    active: bool = True
    
    # Assignment
    salesperson: Optional[str] = None
    team_name: Optional[str] = None
    partner_id: Optional[int] = None
    
    # Contact
    contact_name: Optional[str] = None
    email_from: Optional[str] = None
    phone: Optional[str] = None
    mobile: Optional[str] = None
    
    # Sales Info
    stage_name: Optional[str] = None
    priority: Optional[str] = None
    
    # Revenue
    prorated_revenue: Optional[Decimal] = None
    recurring_revenue: Optional[Decimal] = None
    
    # Dates
    date_deadline: Optional[date] = None
    date_open: Optional[datetime] = None
    date_closed: Optional[datetime] = None
    date_last_stage_update: Optional[datetime] = None
    
    # Metadata
    create_date: Optional[datetime] = None
    write_date: Optional[datetime] = None
    
    description: Optional[str] = None
    
    class Config:
        from_attributes = True


class OpportunitySummary(BaseModel):
    """Aggregated opportunity statistics"""
    total_count: int
    open_count: int
    won_count: int
    lost_count: int
    
    total_expected_revenue: Decimal
    total_won_revenue: Decimal
    win_rate: float  # percentage
    
    average_deal_size: Decimal
    average_sales_cycle_days: Optional[float] = None


# ==================== AI Query Schemas ====================

class NaturalLanguageQuery(BaseModel):
    """Natural language query request"""
    query: str = Field(..., description="Natural language question about CRM data", min_length=5)
    max_results: Optional[int] = Field(100, description="Maximum number of results", ge=1, le=1000)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "Show me all customers from California with open opportunities over $50,000",
                "max_results": 50
            }
        }


class QueryResult(BaseModel):
    """Result of natural language query"""
    query: str
    sql_query: str
    results: List[dict]
    result_count: int
    explanation: Optional[str] = None


class AISummaryRequest(BaseModel):
    """Request for AI-powered summary"""
    partner_id: int
    include_opportunities: bool = True
    include_history: bool = False
    style: str = Field("professional", description="Summary style: professional, detailed, brief")
    
    class Config:
        json_schema_extra = {
            "example": {
                "partner_id": 123,
                "include_opportunities": True,
                "style": "detailed"
            }
        }


class AISummaryResponse(BaseModel):
    """AI-generated summary response"""
    partner_id: int
    partner_name: str
    summary: str
    key_insights: List[str]
    recommendations: Optional[List[str]] = None
    generated_at: datetime = Field(default_factory=datetime.now)


# ==================== Statistics Schemas ====================

class CRMStats(BaseModel):
    """Overall CRM statistics"""
    total_customers: int
    active_customers: int
    total_opportunities: int
    open_opportunities: int
    
    total_pipeline_value: Decimal
    average_deal_size: Decimal
    
    win_rate: float
    average_sales_cycle_days: Optional[float] = None


# ==================== Generic Response Schemas ====================

class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    status: str = "success"


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: Optional[str] = None
    status: str = "error"

