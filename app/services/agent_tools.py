"""
Agent Tools - All tools for the CRM Agent
Provides structured data access through SQL executors and Pydantic models
All tools return JSON format for agent consumption
"""
from typing import Dict, Any, Optional, List
from langchain.tools import Tool, StructuredTool
from pydantic import BaseModel, Field
import structlog
import json

from app.services.crm_service import CRMService
from app.database import get_db_sync

logger = structlog.get_logger()


# Input schemas for tools with optional parameters
class SearchContactsInput(BaseModel):
    """Input for search_contacts tool"""
    search_query: str = Field(default="", description="Search term for customer name or email. Leave empty to list all.")


class ListOpportunitiesInput(BaseModel):
    """Input for list_opportunities tool"""
    partner_id: str = Field(default="", description="Customer ID to filter opportunities. Leave empty for all opportunities.")


class ListOpportunitiesByStageInput(BaseModel):
    """Input for list_opportunities_by_stage tool"""
    stage_name: str = Field(description="Stage name to filter by (e.g., 'Qualified', 'New', 'Won', 'Proposition')")
    partner_id: str = Field(default="", description="Customer ID to filter opportunities. Leave empty for all.")


class ListLostOpportunitiesInput(BaseModel):
    """Input for list_lost_opportunities tool"""
    partner_id: str = Field(default="", description="Customer ID to filter lost opportunities. Leave empty for all lost opportunities.")


class OpportunitySummaryInput(BaseModel):
    """Input for get_opportunity_summary tool"""
    partner_id: str = Field(default="", description="Customer ID for customer-specific summary. Leave empty for overall pipeline summary.")


class AgentTools:
    """
    Collection of tools for the CRM Agent
    Each tool uses the CRMService layer which executes SQL and returns Pydantic models
    Tools convert Pydantic models to JSON for agent consumption
    """
    
    @staticmethod
    def _execute_with_db(func):
        """Decorator to handle database session management"""
        def wrapper(*args, **kwargs):
            db = next(get_db_sync())
            try:
                service = CRMService(db)
                return func(service, *args, **kwargs)
            except Exception as e:
                logger.error("Tool execution failed", error=str(e))
                return json.dumps({"error": str(e)})
            finally:
                db.close()
        return wrapper
    
    # ==================== Contact/Customer Tools ====================
    
    @staticmethod
    @_execute_with_db
    def search_contacts(service: CRMService, search_query: str = "") -> str:
        """
        Search for contacts/customers using SQL query.
        Returns basic contact list in JSON format.
        
        Args:
            search_query: Optional search term (name or email)
            
        Returns:
            JSON array of contacts with basic fields
        """
        logger.info("🔍 Tool: search_contacts", query=search_query)
        
        # Execute SQL query through service (returns Pydantic models)
        contacts = service.list_customers(
            skip=0,
            limit=50,
            active_only=True,
            search=search_query if search_query else None
        )
        
        if not contacts:
            return json.dumps({"message": "No contacts found", "data": []})
        
        # Convert Pydantic models to JSON
        result = []
        for contact in contacts[:20]:  # Limit to 20 for token efficiency
            result.append({
                "id": contact.id,
                "name": contact.name,
                "email": contact.email,
                "phone": contact.phone,
                "city": contact.city,
                "is_company": contact.is_company
            })
        
        return json.dumps({
            "message": f"Found {len(result)} contacts",
            "data": result
        }, indent=2)
    
    @staticmethod
    @_execute_with_db
    def get_contact_profile(service: CRMService, partner_id: str) -> str:
        """
        Get complete profile of a specific contact with all TAS details.
        Executes SQL query and returns comprehensive Pydantic model as JSON.
        
        Args:
            partner_id: The contact/partner ID (as string)
            
        Returns:
            JSON object with complete customer profile
        """
        logger.info("🔍 Tool: get_contact_profile", partner_id=partner_id)
        
        try:
            pid = int(partner_id)
        except ValueError:
            return json.dumps({"error": f"Invalid partner_id: {partner_id}"})
        
        # Execute SQL query through service (returns Pydantic model)
        customer = service.get_customer_tas(pid)
        
        if not customer:
            return json.dumps({"error": f"Customer {partner_id} not found"})
        
        # Convert Pydantic model to structured JSON
        profile = {
            "basic_info": {
                "id": customer.id,
                "name": customer.name,
                "email": customer.email,
                "phone": customer.phone,
                "mobile": customer.mobile,
                "city": customer.city,
                "is_company": customer.is_company
            },
            "personal_profile": {
                "age": customer.age,
                "gender": customer.gender,
                "education": customer.highest_education_level,
                "marital_status": customer.marital_status
            },
            "employment": {
                "occupation": customer.occupation_job_title,
                "employer": customer.employer_name,
                "income_range": customer.monthly_income_range
            },
            "business_info": {
                "business_name": customer.business_trading_name,
                "sector": customer.sector_of_business,
                "industry": customer.industry_category,
                "turnover_range": customer.annual_sales_turnover_range,
                "employees": customer.number_of_employees
            },
            "banking_relationship": {
                "current_bank": customer.major_bank_used_currently,
                "satisfaction": customer.level_of_satisfaction,
                "digital_usage": customer.digital_banking_usage_level
            },
            "intelligence": {
                "competitive_advantage": customer.competitive_advantage,
                "key_challenges": customer.key_business_challenges,
                "opportunities_for_coopbank": customer.opportunities_for_coopbank
            }
        }
        
        return json.dumps(profile, indent=2)
    
    @staticmethod
    @_execute_with_db
    def get_customer_summary(service: CRMService, partner_id: str) -> str:
        """
        Get comprehensive customer summary with opportunity statistics.
        Executes SQL aggregation query and returns Pydantic model as JSON.
        
        Args:
            partner_id: The contact/partner ID (as string)
            
        Returns:
            JSON object with customer summary and stats
        """
        logger.info("🔍 Tool: get_customer_summary", partner_id=partner_id)
        
        try:
            pid = int(partner_id)
        except ValueError:
            return json.dumps({"error": f"Invalid partner_id: {partner_id}"})
        
        # Execute SQL aggregation query through service
        summary = service.get_customer_summary(pid)
        
        if not summary:
            return json.dumps({"error": f"Customer {partner_id} not found"})
        
        # Convert Pydantic model to JSON
        result = {
            "partner_id": summary.partner_id,
            "partner_name": summary.partner_name,
            "email": summary.email,
            "phone": summary.phone,
            "opportunities": {
                "total": summary.total_opportunities,
                "open": summary.open_opportunities,
                "won": summary.won_opportunities,
                "lost": summary.lost_opportunities
            },
            "revenue": {
                "total_expected": float(summary.total_expected_revenue),
                "total_won": float(summary.total_won_revenue),
                "average_deal_size": float(summary.average_deal_size)
            },
            "timeline": {
                "first_contact": summary.first_contact_date.isoformat() if summary.first_contact_date else None,
                "last_activity": summary.last_activity_date.isoformat() if summary.last_activity_date else None
            },
            "is_active": summary.is_active
        }
        
        return json.dumps(result, indent=2)
    
    # ==================== Opportunity Tools ====================
    
    @staticmethod
    @_execute_with_db
    def list_opportunities_by_stage(service: CRMService, stage_name: str, partner_id: str = "") -> str:
        """
        List opportunities filtered by stage name.
        Executes SQL query with stage filtering.
        
        Args:
            stage_name: Stage name to filter by (e.g., "Qualified", "New", "Won")
            partner_id: Optional customer ID to filter
            
        Returns:
            JSON array of opportunities in that stage
        """
        logger.info("🔍 Tool: list_opportunities_by_stage", stage=stage_name, partner_id=partner_id)
        
        pid = None
        if partner_id:
            try:
                pid = int(partner_id)
            except ValueError:
                return json.dumps({"error": f"Invalid partner_id: {partner_id}"})
        
        # Execute SQL query through service
        opportunities = service.list_opportunities_by_stage(
            stage_name=stage_name,
            partner_id=pid,
            active_only=True,
            skip=0,
            limit=100
        )
        
        if not opportunities:
            return json.dumps({"message": f"No opportunities found in '{stage_name}' stage", "data": []})
        
        # Convert Pydantic models to JSON
        result = []
        for opp in opportunities:
            result.append({
                "id": opp.id,
                "name": opp.name,
                "partner_name": opp.partner_name,
                "stage": opp.stage_name,
                "expected_revenue": float(opp.expected_revenue) if opp.expected_revenue else 0,
                "probability": float(opp.probability) if opp.probability else 0,
                "salesperson": opp.salesperson,
                "team": opp.team_name,
                "contact_name": opp.contact_name,
                "email": opp.email_from
            })
        
        return json.dumps({
            "message": f"Found {len(result)} opportunities in '{stage_name}' stage",
            "data": result
        }, indent=2)
    
    @staticmethod
    @_execute_with_db
    def list_lost_opportunities(service: CRMService, partner_id: str = "") -> str:
        """
        List lost opportunities using SQL query.
        Can optionally filter by customer.
        
        Args:
            partner_id: Optional customer ID to filter (empty string for all)
            
        Returns:
            JSON array of lost opportunities
        """
        logger.info("🔍 Tool: list_lost_opportunities", partner_id=partner_id)
        
        pid = None
        if partner_id:
            try:
                pid = int(partner_id)
            except ValueError:
                return json.dumps({"error": f"Invalid partner_id: {partner_id}"})
        
        # Execute SQL query through service
        opportunities = service.list_lost_opportunities(
            partner_id=pid,
            skip=0,
            limit=50
        )
        
        if not opportunities:
            return json.dumps({"message": "No lost opportunities found", "data": []})
        
        # Convert Pydantic models to JSON
        result = []
        for opp in opportunities[:20]:
            result.append({
                "id": opp.id,
                "name": opp.name,
                "partner_name": opp.partner_name,
                "stage": opp.stage_name,
                "expected_revenue": float(opp.expected_revenue) if opp.expected_revenue else 0,
                "probability": float(opp.probability) if opp.probability else 0,
                "salesperson": opp.salesperson,
                "team": opp.team_name,
                "date_closed": opp.date_closed.isoformat() if opp.date_closed else None
            })
        
        return json.dumps({
            "message": f"Found {len(result)} lost opportunities",
            "data": result
        }, indent=2)
    
    @staticmethod
    @_execute_with_db
    def list_opportunities(service: CRMService, partner_id: str = "") -> str:
        """
        List sales opportunities using SQL query.
        Can optionally filter by customer.
        
        Args:
            partner_id: Optional customer ID to filter (empty string for all)
            
        Returns:
            JSON array of opportunities
        """
        logger.info("🔍 Tool: list_opportunities", partner_id=partner_id)
        
        pid = None
        if partner_id:
            try:
                pid = int(partner_id)
            except ValueError:
                return json.dumps({"error": f"Invalid partner_id: {partner_id}"})
        
        # Execute SQL query through service
        opportunities = service.list_opportunities(
            partner_id=pid,
            active_only=True,
            skip=0,
            limit=50
        )
        
        if not opportunities:
            return json.dumps({"message": "No opportunities found", "data": []})
        
        # Convert Pydantic models to JSON
        result = []
        for opp in opportunities[:20]:
            result.append({
                "id": opp.id,
                "name": opp.name,
                "partner_name": opp.partner_name,
                "stage": opp.stage_name,
                "expected_revenue": float(opp.expected_revenue) if opp.expected_revenue else 0,
                "probability": float(opp.probability) if opp.probability else 0,
                "salesperson": opp.salesperson,
                "team": opp.team_name
            })
        
        return json.dumps({
            "message": f"Found {len(result)} opportunities",
            "data": result
        }, indent=2)
    
    @staticmethod
    @_execute_with_db
    def get_opportunity_detail(service: CRMService, opportunity_id: str) -> str:
        """
        Get detailed opportunity information.
        Executes SQL query with joins and returns Pydantic model as JSON.
        
        Args:
            opportunity_id: The opportunity ID (as string)
            
        Returns:
            JSON object with complete opportunity details
        """
        logger.info("🔍 Tool: get_opportunity_detail", opportunity_id=opportunity_id)
        
        try:
            oid = int(opportunity_id)
        except ValueError:
            return json.dumps({"error": f"Invalid opportunity_id: {opportunity_id}"})
        
        # Execute SQL query through service
        opp = service.get_opportunity(oid)
        
        if not opp:
            return json.dumps({"error": f"Opportunity {opportunity_id} not found"})
        
        # Convert Pydantic model to JSON
        result = {
            "id": opp.id,
            "name": opp.name,
            "type": opp.type,
            "active": opp.active,
            "customer": {
                "partner_id": opp.partner_id,
                "partner_name": opp.partner_name,
                "contact_name": opp.contact_name,
                "email": opp.email_from,
                "phone": opp.phone,
                "mobile": opp.mobile
            },
            "sales_info": {
                "salesperson": opp.salesperson,
                "team": opp.team_name,
                "stage": opp.stage_name,
                "priority": opp.priority
            },
            "financial": {
                "expected_revenue": float(opp.expected_revenue) if opp.expected_revenue else 0,
                "probability": float(opp.probability) if opp.probability else 0,
                "prorated_revenue": float(opp.prorated_revenue) if opp.prorated_revenue else 0,
                "recurring_revenue": float(opp.recurring_revenue) if opp.recurring_revenue else 0
            },
            "timeline": {
                "deadline": opp.date_deadline.isoformat() if opp.date_deadline else None,
                "opened": opp.date_open.isoformat() if opp.date_open else None,
                "closed": opp.date_closed.isoformat() if opp.date_closed else None,
                "last_stage_update": opp.date_last_stage_update.isoformat() if opp.date_last_stage_update else None,
                "created": opp.create_date.isoformat() if opp.create_date else None,
                "updated": opp.write_date.isoformat() if opp.write_date else None
            },
            "description": opp.description
        }
        
        return json.dumps(result, indent=2)
    
    @staticmethod
    @_execute_with_db
    def get_opportunity_summary(service: CRMService, partner_id: str = "") -> str:
        """
        Get aggregated opportunity statistics using SQL aggregation.
        Returns pipeline summary in JSON format.
        
        Args:
            partner_id: Optional customer ID for customer-specific summary (empty for all)
            
        Returns:
            JSON object with opportunity statistics
        """
        logger.info("🔍 Tool: get_opportunity_summary", partner_id=partner_id)
        
        pid = None
        if partner_id:
            try:
                pid = int(partner_id)
            except ValueError:
                return json.dumps({"error": f"Invalid partner_id: {partner_id}"})
        
        # Execute SQL aggregation query through service
        summary = service.get_opportunity_summary(partner_id=pid)
        
        # Convert Pydantic model to JSON
        result = {
            "opportunities": {
                "total": summary.total_count,
                "open": summary.open_count,
                "won": summary.won_count,
                "lost": summary.lost_count
            },
            "revenue": {
                "total_expected": float(summary.total_expected_revenue),
                "total_won": float(summary.total_won_revenue),
                "average_deal_size": float(summary.average_deal_size)
            },
            "performance": {
                "win_rate": float(summary.win_rate),
                "average_sales_cycle_days": float(summary.average_sales_cycle_days) if summary.average_sales_cycle_days else None
            }
        }
        
        return json.dumps(result, indent=2)
    
    # ==================== CRM Statistics Tools ====================
    
    @staticmethod
    @_execute_with_db
    def get_crm_stats(service: CRMService) -> str:
        """
        Get overall CRM statistics using SQL aggregations.
        Returns comprehensive CRM metrics in JSON format.
        
        Returns:
            JSON object with overall CRM statistics
        """
        logger.info("🔍 Tool: get_crm_stats")
        
        # Execute SQL aggregation queries through service
        stats = service.get_crm_stats()
        
        # Convert Pydantic model to JSON
        result = {
            "customers": {
                "total": stats.total_customers,
                "active": stats.active_customers
            },
            "opportunities": {
                "total": stats.total_opportunities,
                "open": stats.open_opportunities
            },
            "pipeline": {
                "total_value": float(stats.total_pipeline_value),
                "average_deal_size": float(stats.average_deal_size)
            },
            "performance": {
                "win_rate": float(stats.win_rate),
                "average_sales_cycle_days": float(stats.average_sales_cycle_days) if stats.average_sales_cycle_days else None
            }
        }
        
        return json.dumps(result, indent=2)


def create_agent_tools() -> List:
    """
    Create and return all LangChain tools for the CRM agent.
    Each tool is a wrapper around AgentTools methods that:
    1. Execute SQL queries through CRMService
    2. Get results as Pydantic models
    3. Convert to JSON for agent consumption
    
    Uses StructuredTool for tools with optional parameters to avoid issues.
    """
    
    tools = [
        # Contact/Customer Tools - Using StructuredTool for optional params
        StructuredTool.from_function(
            func=AgentTools.search_contacts,
            name="search_contacts",
            description="""Search for contacts/customers by name or email. Returns basic list with IDs. 
Use this FIRST when user asks about customers or mentions a customer name.
Leave search_query empty to list all customers.""",
            args_schema=SearchContactsInput
        ),
        
        Tool(
            name="get_contact_profile",
            func=lambda partner_id: AgentTools.get_contact_profile(partner_id=partner_id),
            description="""Get complete profile of a specific contact including personal info, business details, 
banking relationships, and intelligence. Use AFTER search_contacts to get detailed information.
Args: partner_id (required string) - the partner ID from search results (e.g., '123')"""
        ),
        
        Tool(
            name="get_customer_summary",
            func=lambda partner_id: AgentTools.get_customer_summary(partner_id=partner_id),
            description="""Get comprehensive customer summary with opportunity statistics and timeline.
Args: partner_id (required string) - the partner ID (e.g., '123')"""
        ),
        
        # Opportunity Tools - Using StructuredTool for optional params
        StructuredTool.from_function(
            func=AgentTools.list_opportunities,
            name="list_opportunities",
            description="""List ACTIVE sales opportunities. Can filter by customer ID. 
Use when user asks about deals, opportunities, or pipeline.
Shows only active opportunities matching what's visible in the CRM UI. Leave partner_id empty to list all active opportunities.""",
            args_schema=ListOpportunitiesInput
        ),
        
        StructuredTool.from_function(
            func=AgentTools.list_opportunities_by_stage,
            name="list_opportunities_by_stage",
            description="""List opportunities filtered by STAGE name (e.g., 'Qualified', 'New', 'Won', 'Proposition', 'Contract').
Use when user asks for opportunities in a specific stage or pipeline phase.
Common stages: New, Qualified, Proposition, Contract, Won. Can also filter by customer ID.""",
            args_schema=ListOpportunitiesByStageInput
        ),
        
        StructuredTool.from_function(
            func=AgentTools.list_lost_opportunities,
            name="list_lost_opportunities",
            description="""List LOST sales opportunities. Can filter by customer ID.
Use when user asks about lost deals, failed opportunities, or closed-lost.
Shows opportunities that were marked as lost. Leave partner_id empty to list all lost opportunities.""",
            args_schema=ListLostOpportunitiesInput
        ),
        
        Tool(
            name="get_opportunity_detail",
            func=lambda opportunity_id: AgentTools.get_opportunity_detail(opportunity_id=opportunity_id),
            description="""Get detailed information about a specific opportunity including customer, 
sales team, financial details, and timeline.
Args: opportunity_id (required string) - the opportunity ID (e.g., '456')"""
        ),
        
        StructuredTool.from_function(
            func=AgentTools.get_opportunity_summary,
            name="get_opportunity_summary",
            description="""Get aggregated opportunity statistics for ACTIVE opportunities including win rate, revenue, and pipeline summary.
Shows only active opportunities matching what's visible in the CRM UI. Leave partner_id empty for overall CRM pipeline summary.""",
            args_schema=OpportunitySummaryInput
        ),
        
        # CRM Statistics Tools
        Tool(
            name="get_crm_stats",
            func=lambda: AgentTools.get_crm_stats(),
            description="""Get overall CRM statistics including customer counts, opportunity pipeline, 
win rates, and sales cycle metrics. Use for dashboard or overview requests."""
        )
    ]
    
    logger.info(f"Created {len(tools)} agent tools")
    return tools

