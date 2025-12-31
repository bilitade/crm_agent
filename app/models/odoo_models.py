"""
SQLAlchemy ORM models for Odoo database tables
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, Text, Date, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class ResPartner(Base):
    """Odoo res.partner table - Customers/Contacts with Custom TAS Fields"""
    __tablename__ = "res_partner"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    complete_name = Column(String, index=True)

    # Contact Information
    email = Column(String)
    phone = Column(String)
    mobile = Column(String)
    website = Column(String)
    lang = Column(String)  # System language preference
    tz = Column(String)    # Timezone
    phone_sanitized = Column(String)  # Sanitized phone number
    email_normalized = Column(String)  # Normalized email

    # Partner Location & Mapping
    partner_latitude = Column(Numeric)   # GPS latitude
    partner_longitude = Column(Numeric)  # GPS longitude

    # Extended Contact Information (Custom Module)
    mobile_number_primary = Column(String)
    mobile_number_secondary = Column(String)
    email_address = Column(String)
    preferred_communication_language = Column(String)
    preferred_communication_method = Column(String)

    # Address
    street = Column(String)
    street2 = Column(String)
    city = Column(String)
    zip = Column(String)
    state_id = Column(Integer, ForeignKey("res_country_state.id"))
    country_id = Column(Integer, ForeignKey("res_country.id"))

    # Extended Address Information (Custom Module)
    home_address = Column(Text)
    business_address_location = Column(Text)
    district_region = Column(String)

    # Business Information
    company_id = Column(Integer)
    parent_id = Column(Integer)  # Parent company relationship
    commercial_partner_id = Column(Integer)  # Commercial partner
    user_id = Column(Integer, ForeignKey("res_users.id"))  # Salesperson
    team_id = Column(Integer, ForeignKey("crm_team.id"))

    vat = Column(String)  # Tax ID
    company_registry = Column(String)  # Company registration details
    ref = Column(String)  # Internal Reference
    company_name = Column(String)  # Company name
    commercial_company_name = Column(String)  # Commercial company name
    industry_id = Column(Integer)
    function = Column(String)  # Job Position
    title = Column(Integer)  # Partner Title (Mr., Mrs., etc.)

    # Business Status
    employee = Column(Boolean)  # Is employee
    partner_share = Column(Boolean)  # Partner share

    # Type and Status
    is_company = Column(Boolean)
    active = Column(Boolean, default=True)
    type = Column(String)  # contact, invoice, delivery, etc.

    # Commercial
    customer_rank = Column(Integer)
    supplier_rank = Column(Integer)

    # Financial
    debit_limit = Column(Numeric)  # Credit limit

    # Colors & Display
    color = Column(Integer)  # Color index for UI

    # Additional Info
    additional_info = Column(String)
    partner_gid = Column(Integer)  # Partner global ID

    # Metadata
    create_date = Column(DateTime)
    write_date = Column(DateTime)
    create_uid = Column(Integer)
    write_uid = Column(Integer)

    # Messaging & Notifications
    message_bounce = Column(Integer)  # Bounce count
    calendar_last_notif_ack = Column(DateTime)  # Last calendar notification ack
    last_time_entries_checked = Column(DateTime)  # Last entries check

    # Signup & Authentication
    signup_type = Column(String)
    signup_expiration = Column(DateTime)
    signup_token = Column(String)

    # Validation & Compliance
    vies_valid = Column(Boolean)  # VIES validation

    # Electronic Invoicing
    peppol_endpoint = Column(String)  # PEPPOL endpoint
    peppol_eas = Column(String)  # PEPPOL EAS
    ubl_cii_format = Column(String)  # UBL/CII format

    # Warnings
    sale_warn = Column(String)  # Sales warning
    sale_warn_msg = Column(Text)  # Sales warning message
    invoice_warn = Column(String)  # Invoice warning
    invoice_warn_msg = Column(Text)  # Invoice warning message

    # Date field
    date = Column(Date)  # General date field

    comment = Column(Text)  # Notes

    # ==================== CUSTOM TAS MODULE FIELDS ====================

    # Personal Information
    age = Column(Integer)
    date_of_birth = Column(Date)
    gender = Column(String)
    nationality_type = Column(String)
    id_type = Column(String)
    id_number = Column(String)
    marital_status = Column(String)
    highest_education_level = Column(String)
    number_of_dependents = Column(Integer)
    length_of_stay_current_address = Column(Integer)

    # Employment Information
    occupation_job_title = Column(String)
    employer_name = Column(String)
    monthly_income_range = Column(String)
    source_of_income = Column(String)
    length_of_relationship = Column(Integer)  # Years with current employer

    # Business Information (for Business Customers)
    business_trading_name = Column(String)
    legal_form_of_business = Column(String)
    business_registration_number = Column(String)
    tax_id_number = Column(String)
    year_established = Column(Integer)
    annual_sales_turnover_range = Column(String)
    sector_of_business = Column(String)
    industry_category = Column(String)
    business_type_niche = Column(String)
    seasonality = Column(String)
    peak_business_months = Column(String)
    branches_outlets = Column(Integer)
    number_of_employees = Column(Integer)
    monthly_average_transactions = Column(Integer)

    # Business Operations
    products_services = Column(Text)
    main_customer_base = Column(Text)
    successor_plan = Column(Text)
    major_costs_expenses = Column(Text)
    current_products_used = Column(Text)
    service_cases_identified = Column(Text)
    main_suppliers = Column(Text)
    key_customers = Column(Text)
    business_partners = Column(Text)
    support_programs_ngo_govt = Column(Text)
    distribution_channels = Column(Text)

    # Competitive Intelligence
    competitors = Column(Text)
    competitive_advantage = Column(Text)
    key_business_challenges = Column(Text)
    financial_pain_points = Column(Text)
    immediate_support_needed = Column(Text)
    long_term_goals = Column(Text)
    opportunities_for_coopbank = Column(Text)
    recent_business_shocks = Column(Text)
    recovery_ability = Column(Text)

    # Banking Relationship
    type_of_relationship = Column(String)
    level_of_satisfaction = Column(String)
    major_bank_used_currently = Column(String)
    digital_banking_usage_level = Column(String)
    payment_methods_used = Column(String)
    accounts_held = Column(Text)
    purpose_of_banking = Column(Text)
    existing_loans = Column(Text)
    reason_for_bank_preference = Column(Text)
    business_stability = Column(String)

    # Decision Making Process
    decision_maker_name = Column(String)
    decision_maker_phone = Column(String)
    decision_maker_role = Column(String)
    influence_level = Column(String)
    bypass_committees = Column(String)
    existing_relationship = Column(Boolean)
    has_means = Column(Boolean)
    has_authority = Column(Boolean)
    has_need = Column(Boolean)

    # Sales Qualification
    man_qualification_notes = Column(Text)
    key_objections = Column(Text)
    additional_notes = Column(Text)

    # ==================== END CUSTOM TAS MODULE FIELDS ====================

    # Relationships
    opportunities = relationship("CRMLead", back_populates="partner", foreign_keys="CRMLead.partner_id")
    

class CRMLead(Base):
    """Odoo crm.lead table - Opportunities/Leads"""
    __tablename__ = "crm_lead"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    
    # Classification
    type = Column(String, nullable=False)  # 'lead' or 'opportunity'
    active = Column(Boolean, default=True)
    
    # Assignment
    user_id = Column(Integer, ForeignKey("res_users.id"))  # Salesperson
    team_id = Column(Integer, ForeignKey("crm_team.id"))
    partner_id = Column(Integer, ForeignKey("res_partner.id"), index=True)
    
    # Contact Information
    contact_name = Column(String)
    email_from = Column(String)
    phone = Column(String)
    mobile = Column(String)
    
    # Address
    street = Column(String)
    street2 = Column(String)
    city = Column(String)
    zip = Column(String)
    state_id = Column(Integer)
    country_id = Column(Integer)
    
    # Sales Information
    stage_id = Column(Integer, ForeignKey("crm_stage.id"))
    priority = Column(String)  # 0=Low, 1=Medium, 2=High, 3=Very High
    probability = Column(Numeric)  # Win probability
    expected_revenue = Column(Numeric)
    
    # Revenue tracking
    prorated_revenue = Column(Numeric)
    recurring_revenue = Column(Numeric)
    recurring_revenue_monthly = Column(Numeric)
    
    # Marketing
    campaign_id = Column(Integer)
    source_id = Column(Integer)
    medium_id = Column(Integer)
    
    # Status and Dates
    date_deadline = Column(Date)
    date_open = Column(DateTime)  # When moved to 'in progress'
    date_closed = Column(DateTime)  # When won/lost
    date_last_stage_update = Column(DateTime)
    
    # Loss tracking
    lost_reason_id = Column(Integer)
    
    # Metadata
    create_date = Column(DateTime)
    write_date = Column(DateTime)
    create_uid = Column(Integer)
    write_uid = Column(Integer)
    
    description = Column(Text)
    company_id = Column(Integer)
    
    # Relationships
    partner = relationship("ResPartner", back_populates="opportunities", foreign_keys=[partner_id])
    stage = relationship("CRMStage", foreign_keys=[stage_id])
    team = relationship("CRMTeam", foreign_keys=[team_id])


class CRMStage(Base):
    """Odoo crm.stage table - Opportunity stages"""
    __tablename__ = "crm_stage"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(JSON)  # Translatable name
    sequence = Column(Integer)
    team_id = Column(Integer, ForeignKey("crm_team.id"))
    
    is_won = Column(Boolean, default=False)
    fold = Column(Boolean, default=False)  # Folded in kanban view
    requirements = Column(Text)
    
    create_date = Column(DateTime)
    write_date = Column(DateTime)


class CRMTeam(Base):
    """Odoo crm.team table - Sales teams"""
    __tablename__ = "crm_team"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(JSON)  # Translatable name
    active = Column(Boolean, default=True)
    
    user_id = Column(Integer, ForeignKey("res_users.id"))  # Team leader
    company_id = Column(Integer)
    
    use_leads = Column(Boolean)
    use_opportunities = Column(Boolean)
    
    # Alias for email integration
    alias_id = Column(Integer)
    
    create_date = Column(DateTime)
    write_date = Column(DateTime)


class ResUsers(Base):
    """Odoo res.users table - System users (salespeople, etc.)"""
    __tablename__ = "res_users"
    
    id = Column(Integer, primary_key=True, index=True)
    login = Column(String, nullable=False)
    partner_id = Column(Integer, ForeignKey("res_partner.id"))
    
    active = Column(Boolean, default=True)
    share = Column(Boolean)  # Portal user
    
    company_id = Column(Integer)
    
    create_date = Column(DateTime)
    write_date = Column(DateTime)


class ResCountry(Base):
    """Odoo res.country table - Countries"""
    __tablename__ = "res_country"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    code = Column(String)  # ISO code


class ResCountryState(Base):
    """Odoo res.country.state table - States/Provinces"""
    __tablename__ = "res_country_state"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    code = Column(String)
    country_id = Column(Integer, ForeignKey("res_country.id"))


class MailMessage(Base):
    """Odoo mail.message table - Messages/Notes/Chatter"""
    __tablename__ = "mail_message"
    
    id = Column(Integer, primary_key=True, index=True)
    subject = Column(String)
    body = Column(Text)  # HTML content
    
    # Linking
    model = Column(String, index=True)  # e.g., 'crm.lead'
    res_id = Column(Integer, index=True)  # Record ID
    
    # Message type
    message_type = Column(String)  # 'comment', 'notification', 'email'
    subtype_id = Column(Integer)  # mail.message.subtype
    
    # Author
    author_id = Column(Integer, ForeignKey("res_partner.id"))
    
    # Email info
    email_from = Column(String)
    reply_to = Column(String)
    
    # Metadata
    date = Column(DateTime)
    create_date = Column(DateTime)
    write_date = Column(DateTime)

