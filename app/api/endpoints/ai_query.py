"""
AI Chat endpoints - Intelligent conversational CRM assistant
Optimized for sales teams with token-efficient responses
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

from app.services.langchain_agent import get_crm_agent

router = APIRouter(prefix="/chat", tags=["AI Chat Assistant"])


# Request/Response Models
class ChatMessage(BaseModel):
    """Single chat message"""
    message: str = Field(..., description="Question about customers or CRM", min_length=3, max_length=500)
    context: Optional[List[Dict]] = Field(None, description="Previous conversation context (last 3 messages)")
    
    class Config:
        json_schema_extra = {
            "examples": [{
                "message": "Show me customers with the highest revenue",
                "context": []
            }, {
                "message": "What about their win rates?",
                "context": [
                    {"question": "Show me top customers", "answer": "Here are the top 5..."}
                ]
            }]
        }


class ChatResponse(BaseModel):
    """Chat response with insights"""
    question: str
    answer: str
    sql_executed: Optional[str] = None
    tokens_used: int
    from_cache: bool = False
    timestamp: str


class PipelineAnalysisRequest(BaseModel):
    """Request for pipeline analysis"""
    team_id: Optional[int] = Field(None, description="Filter by sales team ID")


class CustomerInsightRequest(BaseModel):
    """Request for customer insights"""
    partner_id: int = Field(..., description="Customer/Partner ID", gt=0)


# ==================== Chat Endpoints ====================

@router.post("/", response_model=ChatResponse, name="chat")
async def chat_with_crm(message: ChatMessage):
    """
    🤖 **Intelligent CRM Chat Assistant**
    
    Ask anything about your customers, opportunities, or sales pipeline in natural language!
    
    **Example Questions:**
    - "Show me all customers from California"
    - "What are my top 10 customers by revenue?"
    - "Which opportunities are stalled in the pipeline?"
    - "Show me win rates by sales team"
    - "List customers with open opportunities over $50,000"
    - "What's the average sales cycle for won deals?"
    - "Which customers haven't been contacted in 30 days?"
    
    **Features:**
    - ✅ Natural language understanding
    - ✅ Automatic SQL generation
    - ✅ Intelligent caching (5min TTL)
    - ✅ Context-aware for follow-up questions
    - ✅ Token-optimized responses
    
    **For Sales Teams:**
    - Quick answers to pipeline questions
    - Customer relationship insights
    - Revenue and forecast analysis
    - Pipeline stage intelligence
    """
    try:
        agent = get_crm_agent()
        result = await agent.chat(message.message, message.context)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Query execution failed")
            )
        
        return ChatResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline-analysis", response_model=Dict[str, Any])
async def analyze_pipeline(request: PipelineAnalysisRequest):
    """
    📊 **Intelligent Pipeline Stage Analysis**
    
    Get comprehensive breakdown of your sales pipeline:
    - Stage-by-stage metrics
    - Opportunity counts and values
    - Win probabilities
    - Average deal sizes
    - Stage aging and velocity
    - Actionable recommendations
    
    **Perfect for:**
    - Pipeline reviews
    - Forecast meetings
    - Sales strategy planning
    - Identifying bottlenecks
    """
    try:
        agent = get_crm_agent()
        analysis = await agent.analyze_pipeline(request.team_id)
        return analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/customer-insights", response_model=Dict[str, Any])
async def get_customer_insights(request: CustomerInsightRequest):
    """
    🎯 **Deep Customer Intelligence**
    
    Get comprehensive insights about a specific customer:
    - Opportunity history and performance
    - Win/loss analysis
    - Revenue contribution
    - Sales cycle metrics
    - Engagement patterns
    - Risk indicators
    - Recommended actions
    
    **Use Cases:**
    - Pre-call research
    - Account planning
    - Renewal strategy
    - Upsell identification
    """
    try:
        agent = get_crm_agent()
        insights = await agent.get_customer_insights(request.partner_id)
        return insights
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/examples", response_model=Dict[str, Any])
def get_example_questions():
    """
    💡 **Example Questions** - Get inspired!
    
    See what you can ask the CRM assistant
    """
    return {
        "customer_queries": [
            "Show me all customers from California",
            "List my top 10 customers by total revenue",
            "Find customers with no recent activity",
            "Which customers have the highest win rates?",
            "Show me customers with open opportunities over $100k"
        ],
        "opportunity_queries": [
            "What opportunities are in the negotiation stage?",
            "Show me stale opportunities over 60 days old",
            "List won deals from last month",
            "Which opportunities have the highest value?",
            "Show me lost opportunities and why they were lost"
        ],
        "pipeline_queries": [
            "What's my total pipeline value?",
            "Show me pipeline by stage",
            "What's the win rate for each sales team?",
            "How many opportunities are in each stage?",
            "What's the average deal size by stage?"
        ],
        "sales_team_queries": [
            "Who are the top performing salespeople?",
            "Show me opportunities by salesperson",
            "What's the average sales cycle by team?",
            "Which team has the highest win rate?",
            "Show me team pipeline values"
        ],
        "analysis_queries": [
            "What's my overall win rate?",
            "Calculate average sales cycle for won deals",
            "Show me revenue forecast by month",
            "What's the conversion rate from lead to opportunity?",
            "Identify customers at risk of churn"
        ],
        "follow_up_examples": [
            {
                "first": "Show me customers in California",
                "then": "What's their total pipeline value?",
                "note": "The assistant remembers context!"
            },
            {
                "first": "List my top 5 customers",
                "then": "Show me their open opportunities",
                "note": "Natural conversation flow"
            }
        ]
    }


@router.delete("/cache")
async def clear_cache():
    """
    🗑️ **Clear Query Cache**
    
    Clear the in-memory query cache.
    Useful for forcing fresh data after bulk updates.
    """
    try:
        agent = get_crm_agent()
        result = agent.clear_cache()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema", response_model=Dict[str, Any])
def get_schema_info():
    """
    📋 **CRM Database Schema**
    
    Get information about the Odoo CRM database structure
    
    **Tables:**
    - res_partner: Customers and contacts
    - crm_lead: Opportunities and leads
    - crm_stage: Pipeline stages
    - crm_team: Sales teams
    - res_users: Salespeople
    """
    return {
        "tables": {
            "res_partner": {
                "description": "Customers and contacts",
                "key_fields": ["id", "name", "email", "phone", "customer_rank", "active"],
                "relationships": ["crm_lead (via partner_id)"]
            },
            "crm_lead": {
                "description": "Opportunities and leads in the sales pipeline",
                "key_fields": ["id", "name", "partner_id", "stage_id", "expected_revenue", "probability", "type"],
                "relationships": ["res_partner", "crm_stage", "res_users", "crm_team"]
            },
            "crm_stage": {
                "description": "Sales pipeline stages",
                "key_fields": ["id", "name", "sequence", "is_won", "fold"],
                "note": "is_won=True means deals in this stage are WON"
            },
            "crm_team": {
                "description": "Sales team organization",
                "key_fields": ["id", "name", "user_id (team leader)"],
                "relationships": ["crm_lead", "res_users"]
            },
            "res_users": {
                "description": "System users (salespeople)",
                "key_fields": ["id", "login", "partner_id"],
                "relationships": ["res_partner (for user details)"]
            }
        },
        "common_patterns": {
            "get_customers": "SELECT * FROM res_partner WHERE customer_rank > 0 AND active = True",
            "get_open_opportunities": "SELECT * FROM crm_lead WHERE type = 'opportunity' AND active = True",
            "get_won_deals": "SELECT l.* FROM crm_lead l JOIN crm_stage s ON l.stage_id = s.id WHERE s.is_won = True",
            "pipeline_by_stage": "SELECT s.name, COUNT(*), SUM(expected_revenue) FROM crm_lead l JOIN crm_stage s ON l.stage_id = s.id GROUP BY s.name"
        },
        "tips": [
            "Always filter by active=True for current records",
            "Use type='opportunity' for qualified opportunities",
            "customer_rank > 0 identifies actual customers",
            "JSON fields like stage.name need: name->>'en_US'",
            "Join with related tables for complete information"
        ]
    }
