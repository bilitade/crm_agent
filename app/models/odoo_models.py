"""
SQLAlchemy ORM models for Odoo database tables
"""
from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, Text, Date, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class ResPartner(Base):
    """Odoo res.partner table - Customers/Contacts"""
    __tablename__ = "res_partner"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    complete_name = Column(String, index=True)
    
    # Contact Information
    email = Column(String)
    phone = Column(String)
    mobile = Column(String)
    website = Column(String)
    
    # Address
    street = Column(String)
    street2 = Column(String)
    city = Column(String)
    zip = Column(String)
    state_id = Column(Integer, ForeignKey("res_country_state.id"))
    country_id = Column(Integer, ForeignKey("res_country.id"))
    
    # Business Information
    company_id = Column(Integer)
    user_id = Column(Integer, ForeignKey("res_users.id"))  # Salesperson
    team_id = Column(Integer, ForeignKey("crm_team.id"))
    
    vat = Column(String)  # Tax ID
    ref = Column(String)  # Internal Reference
    industry_id = Column(Integer)
    function = Column(String)  # Job Position
    title = Column(Integer)  # Partner Title (Mr., Mrs., etc.)
    
    # Type and Status
    is_company = Column(Boolean)
    active = Column(Boolean, default=True)
    type = Column(String)  # contact, invoice, delivery, etc.
    
    # Commercial
    customer_rank = Column(Integer)
    supplier_rank = Column(Integer)
    
    # Metadata
    create_date = Column(DateTime)
    write_date = Column(DateTime)
    create_uid = Column(Integer)
    write_uid = Column(Integer)
    
    comment = Column(Text)  # Notes
    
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

