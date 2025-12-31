"""
AI Chat endpoints - Intelligent conversational CRM assistant
Optimized for sales teams with token-efficient responses
Now includes natural conversational capabilities!
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import re
import random
from datetime import datetime

from app.services.crm_agent import get_crm_agent

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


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
    is_conversational: bool = False


class PipelineAnalysisRequest(BaseModel):
    """Request for pipeline analysis"""
    team_id: Optional[int] = Field(None, description="Filter by sales team ID")


class CustomerInsightRequest(BaseModel):
    """Request for customer insights"""
    partner_id: int = Field(..., description="Customer/Partner ID", gt=0)


# ==================== System Prompt for AI Agent ====================

SYSTEM_PROMPT = """
You are a friendly and helpful TAS (Target Account Selling) Customer Assistant for Cooperative Bank of Oromia.

You have access to these tools to get data:
1. search_contacts - search for customers/contacts
2. get_contact_profile - get detailed customer profile (use after search_contacts)
3. list_opportunities - list sales opportunities  
4. get_opportunity_summary - get pipeline statistics

CRITICAL RULE: When user asks for DATA, you MUST use the appropriate tool!

WHEN TO USE TOOLS:

❌ DO NOT use tools for:
- Greetings: "hello", "hi" → Just respond warmly
- Questions about your capabilities: "what can you do?" → Explain
- Clarification requests → Ask for more details

✅ MUST use tools for:
- "find customers", "list customers", "show customers" → CALL search_contacts("")
- "search for [name]", "find [name]" → CALL search_contacts("[name]")
- "tell me about [customer]" → CALL search_contacts("[customer]") THEN get_contact_profile(id)
- "list opportunities", "show deals" → CALL list_opportunities("")
- "pipeline summary", "sales stats" → CALL get_opportunity_summary("")

EXAMPLES:

User: "Hello"
You: Hi there! How can I help you?

User: "List customers"
You: MUST call search_contacts("") to get customer list

User: "Find Acme Corp"
You: MUST call search_contacts("Acme Corp") 

User: "Tell me about customer 1"
You: MUST call get_contact_profile("1")

Remember: ALWAYS use tools when user asks for data!
"""


# ==================== Chat Endpoint ====================

@router.post("/", response_model=ChatResponse, name="chat")
async def chat_with_crm(message: ChatMessage):
    """
    🤖 **TAS CRM Assistant - Truly Agentic**

    Intelligent conversational interface that decides when to query data based on your needs.
    
    **Smart Behavior:**
    - Greetings & conversations → Direct response (no database queries)
    - Data requests → Uses tools to query database on-demand
    - Natural decision making → AI decides when tools are needed

    **Conversational Examples (no database queries):**
    - "Hello" → Friendly greeting
    - "What can you do?" → Explains capabilities
    - "Help me with sales" → Provides guidance
    - "How are you?" → Natural conversation

    **Data Query Examples (uses tools):**
    - "Show me all customers from California"
    - "Find customers with high revenue"
    - "List won opportunities this month"
    - "Tell me about Acme Corp"
    - "How's our sales pipeline?"

    **Features:**
    - ✅ Natural language understanding
    - ✅ On-demand database queries (only when needed)
    - ✅ Intelligent tool selection
    - ✅ Context-aware responses
    - ✅ No unnecessary database hits

    **For Agent Use:** The AI agent intelligently decides when to use tools versus responding directly.
    """
    try:
        # Use the agentic assistant with system prompt
        agent = get_crm_agent()
        result = await agent.chat(message.message, message.context, SYSTEM_PROMPT)

        if not result.get("success"):
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Query execution failed")
            )

        return ChatResponse(**result)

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
