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
    """Detailed partner information (Basic)"""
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


class PartnerDetailTAS(PartnerBase):
    """Comprehensive partner information with TAS custom fields"""
    id: int
    complete_name: Optional[str] = None

    # Contact Information
    website: Optional[str] = None
    lang: Optional[str] = None  # System language preference
    tz: Optional[str] = None    # Timezone
    phone_sanitized: Optional[str] = None
    email_normalized: Optional[str] = None
    mobile_number_primary: Optional[str] = None
    mobile_number_secondary: Optional[str] = None
    email_address: Optional[str] = None
    preferred_communication_language: Optional[str] = None
    preferred_communication_method: Optional[str] = None

    # Location
    partner_latitude: Optional[Decimal] = None
    partner_longitude: Optional[Decimal] = None

    # Address
    street: Optional[str] = None
    street2: Optional[str] = None
    zip: Optional[str] = None
    state: Optional[str] = None
    home_address: Optional[str] = None
    business_address_location: Optional[str] = None
    district_region: Optional[str] = None

    # Business
    vat: Optional[str] = None
    company_registry: Optional[str] = None
    company_name: Optional[str] = None
    commercial_company_name: Optional[str] = None
    ref: Optional[str] = None
    function: Optional[str] = None

    # Financial
    debit_limit: Optional[Decimal] = None

    # Status
    is_company: Optional[bool] = False
    active: Optional[bool] = True
    customer_rank: Optional[int] = 0
    supplier_rank: Optional[int] = 0

    # ==================== TAS CUSTOM FIELDS ====================

    # Personal Information
    age: Optional[int] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    nationality_type: Optional[str] = None
    id_type: Optional[str] = None
    id_number: Optional[str] = None
    marital_status: Optional[str] = None
    highest_education_level: Optional[str] = None
    number_of_dependents: Optional[int] = None
    length_of_stay_current_address: Optional[int] = None

    # Employment Information
    occupation_job_title: Optional[str] = None
    employer_name: Optional[str] = None
    monthly_income_range: Optional[str] = None
    source_of_income: Optional[str] = None
    length_of_relationship: Optional[int] = None

    # Business Information (for Business Customers)
    business_trading_name: Optional[str] = None
    legal_form_of_business: Optional[str] = None
    business_registration_number: Optional[str] = None
    tax_id_number: Optional[str] = None
    year_established: Optional[int] = None
    annual_sales_turnover_range: Optional[str] = None
    sector_of_business: Optional[str] = None
    industry_category: Optional[str] = None
    business_type_niche: Optional[str] = None
    seasonality: Optional[str] = None
    peak_business_months: Optional[str] = None
    branches_outlets: Optional[int] = None
    number_of_employees: Optional[int] = None
    monthly_average_transactions: Optional[int] = None

    # Business Operations
    products_services: Optional[str] = None
    main_customer_base: Optional[str] = None
    successor_plan: Optional[str] = None
    major_costs_expenses: Optional[str] = None
    current_products_used: Optional[str] = None
    service_cases_identified: Optional[str] = None
    main_suppliers: Optional[str] = None
    key_customers: Optional[str] = None
    business_partners: Optional[str] = None
    support_programs_ngo_govt: Optional[str] = None
    distribution_channels: Optional[str] = None

    # Competitive Intelligence
    competitors: Optional[str] = None
    competitive_advantage: Optional[str] = None
    key_business_challenges: Optional[str] = None
    financial_pain_points: Optional[str] = None
    immediate_support_needed: Optional[str] = None
    long_term_goals: Optional[str] = None
    opportunities_for_coopbank: Optional[str] = None
    recent_business_shocks: Optional[str] = None
    recovery_ability: Optional[str] = None

    # Banking Relationship
    type_of_relationship: Optional[str] = None
    level_of_satisfaction: Optional[str] = None
    major_bank_used_currently: Optional[str] = None
    digital_banking_usage_level: Optional[str] = None
    payment_methods_used: Optional[str] = None
    accounts_held: Optional[str] = None
    purpose_of_banking: Optional[str] = None
    existing_loans: Optional[str] = None
    reason_for_bank_preference: Optional[str] = None
    business_stability: Optional[str] = None

    # Decision Making Process
    decision_maker_name: Optional[str] = None
    decision_maker_phone: Optional[str] = None
    decision_maker_role: Optional[str] = None
    influence_level: Optional[str] = None
    bypass_committees: Optional[str] = None
    existing_relationship: Optional[bool] = None
    has_means: Optional[bool] = None
    has_authority: Optional[bool] = None
    has_need: Optional[bool] = None

    # Sales Qualification
    man_qualification_notes: Optional[str] = None
    key_objections: Optional[str] = None
    additional_notes: Optional[str] = None

    # ==================== END TAS CUSTOM FIELDS ====================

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

