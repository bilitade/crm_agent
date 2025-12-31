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


# ==================== Conversational Logic ====================

def is_conversational_message(message: str) -> bool:
    """
    Detect if a message is casual conversation (not a CRM query)
    """
    message_lower = message.lower().strip()

    # Greetings and casual conversation patterns
    casual_patterns = [
        r'^hi\b',
        r'^hello\b',
        r'^hey\b',
        r'^good\s+(morning|afternoon|evening)\b',
        r'^how\s+are\s+you\b',
        r'^what\'?s\s+up\b',
        r'^how\s+do\s+you\s+do\b',
        r'^nice\s+to\s+meet\s+you\b',
        r'^thanks\b',
        r'^thank\s+you\b',
        r'^bye\b',
        r'^goodbye\b',
        r'^see\s+you\b',
        r'^later\b',
        r'^help\b',
        r'^who\s+are\s+you\b',
        r'^what\s+can\s+you\s+do\b',
        r'^what\s+are\s+you\b',
        r'^tell\s+me\s+about\s+yourself\b',
        r'^can\s+you\s+help\s+me\b',
        r'^i\s+need\s+help\b',
        r'^can\s+you\b',
        r'^do\s+you\b',
        r'^are\s+you\b'
    ]

    # Very short messages (1-3 words) are likely casual
    if len(message.split()) <= 3:
        return True

    # Check against patterns
    for pattern in casual_patterns:
        if re.search(pattern, message_lower):
            return True

    return False


def get_conversational_response(message: str) -> Dict[str, Any]:
    """
    Generate a natural conversational response
    """
    message_lower = message.lower().strip()

    # Greetings
    if re.search(r'^hi\b|^hello\b|^hey\b', message_lower):
        responses = [
            "Hello! 👋 I'm your TAS Customer Profile Assistant for Cooperative Bank of Oromia. How can I help you with your target account selling today?",
            "Hi there! 🏦 I'm the TAS AI assistant for Cooperative Bank of Oromia. Ready to help you with customer insights and account selling strategies!",
            "Hey! 💼 Your TAS assistant is here! Let's explore customer profiles and optimize your account selling targets.",
            "Hello! 🤖 Cooperative Bank of Oromia TAS assistant ready. What customer insights do you need today?"
        ]
        return {
            "question": message,
            "answer": random.choice(responses),
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # Good morning/afternoon/evening
    if re.search(r'^good\s+(morning|afternoon|evening)', message_lower):
        time_of_day = re.search(r'^good\s+(morning|afternoon|evening)', message_lower).group(1)
        responses = {
            "morning": "Good morning! ☀️ Ready to excel in your TAS account selling targets today?",
            "afternoon": "Good afternoon! 🌤️ How are your customer acquisition goals progressing? I can help analyze your target accounts.",
            "evening": "Good evening! 🌙 Let's review today's TAS performance and plan for tomorrow's account selling success."
        }
        return {
            "question": message,
            "answer": responses[time_of_day],
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # How are you?
    if re.search(r'how\s+are\s+you', message_lower):
        responses = [
            "I'm doing excellent, thank you! 🏦 Ready to help you achieve your TAS account selling targets. What customer insights do you need?",
            "Perfect! 🤖 Your TAS assistant is fully operational. Let's work on growing Cooperative Bank of Oromia's customer base.",
            "I'm fantastic! 💼 Ready to help you identify high-value target accounts and optimize your selling strategies."
        ]
        return {
            "question": message,
            "answer": random.choice(responses),
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # What's up?
    if re.search(r'what\'?s\s+up', message_lower):
        responses = [
            "Ready to help you crush your TAS targets! 📊 What customer segments or account opportunities are you focusing on today?",
            "All systems operational! 🏦 Let's identify the best target accounts for Cooperative Bank of Oromia. What would you like to explore?",
            "Prepared to support your account selling success! 💼 Ready to analyze customer profiles and optimize your selling strategies."
        ]
        return {
            "question": message,
            "answer": random.choice(responses),
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # Who are you / What can you do?
    if re.search(r'who\s+are\s+you|what\s+are\s+you|tell\s+me\s+about\s+yourself', message_lower):
        return {
            "question": message,
            "answer": """I'm your TAS Customer Profile Assistant for Cooperative Bank of Oromia! 🏦🤖

I help the Target Account Selling team identify, analyze, and engage high-value customers for account acquisition and relationship deepening.

**What I can do:**
• 👥 **Customer Profiling**: Analyze customer demographics, behavior, and potential
• 📊 **Target Account Analysis**: Identify high-value prospects and account opportunities
• 💼 **Relationship Insights**: Track customer engagement and account utilization
• 📈 **Sales Performance**: Monitor TAS team progress and conversion rates
• 🔍 **Market Intelligence**: Provide insights on customer segments and opportunities
• 💬 **Natural Conversations**: Chat about customer strategies and account selling tactics

**Try asking me:**
- "Show me high-value customers in Addis Ababa"
- "Which customers have low account utilization?"
- "Find potential business customers in manufacturing"
- "What are the top target accounts this month?"
- "Show me customer engagement by segment"

**My Mission:** Help Cooperative Bank of Oromia grow through strategic account selling and customer relationship management.

What customer insights do you need today?""",
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # Help
    if re.search(r'^help\b|can\s+you\s+help|need\s+help', message_lower):
        return {
            "question": message,
            "answer": """I'd be delighted to help! 🏦🤖

**I can help you with TAS (Target Account Selling) strategies:**
• 👥 **Customer Segmentation**: Analyze customers by industry, location, and potential
• 💼 **Account Profiling**: Identify high-value target accounts and relationship opportunities
• 📊 **Performance Tracking**: Monitor TAS team progress and conversion metrics
• 🔍 **Prospect Identification**: Find potential customers for account acquisition
• 📈 **Engagement Analysis**: Track customer utilization and relationship strength
• 💬 **Strategy Discussions**: Chat about account selling tactics and customer acquisition

**Try asking me:**
- "Show me manufacturing companies in Oromia"
- "Which customers have low account utilization?"
- "Find high-potential business customers"
- "What are our top target accounts this quarter?"
- "Show me customer acquisition trends"
- "Who are our most engaged customers?"

**TAS Focus Areas:**
- Business account acquisition
- Customer relationship deepening
- Market expansion in key sectors
- Performance optimization

Just ask me anything about customers, accounts, or TAS strategies in plain language!""",
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # Thanks
    if re.search(r'thanks|thank\s+you', message_lower):
        responses = [
            "You're welcome! 😊 Happy to support Cooperative Bank of Oromia's TAS success.",
            "My pleasure! 🏦 Let me know if you need more customer insights for your account selling.",
            "Glad I could help! 📊 What else would you like to explore for your TAS targets?",
            "You're welcome! 👋 Feel free to ask anytime about customer profiles or account strategies."
        ]
        return {
            "question": message,
            "answer": random.choice(responses),
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # Bye/Goodbye
    if re.search(r'bye|goodbye|see\s+you|later', message_lower):
        responses = [
            "Goodbye! 👋 Have a successful day achieving your TAS targets!",
            "See you later! 🏦 Keep growing Cooperative Bank of Oromia's customer base!",
            "Take care! 📊 Come back anytime for customer insights and account selling strategies.",
            "Bye! 👋 Let me know if you need help with target account identification or customer profiling."
        ]
        return {
            "question": message,
            "answer": random.choice(responses),
            "sql_executed": None,
            "tokens_used": 0,
            "from_cache": False,
            "timestamp": datetime.utcnow().isoformat(),
            "is_conversational": True
        }

    # Default conversational response
    responses = [
        "I'm here to support your TAS goals! 🏦 What would you like to know about customer profiles or account selling strategies?",
        "I'd love to help you identify target accounts! 📊 What customer segments or opportunities are you exploring?",
        "I'm your TAS assistant for Cooperative Bank of Oromia! 👋 Ask me anything about customers, accounts, or selling strategies.",
        "Ready to help you grow the bank's customer base! 🔍 What insights do you need for your target account selling?"
    ]
    return {
        "question": message,
        "answer": random.choice(responses),
        "sql_executed": None,
        "tokens_used": 0,
        "from_cache": False,
        "timestamp": datetime.utcnow().isoformat(),
        "is_conversational": True
    }


# ==================== Chat Endpoints ====================

@router.post("/", response_model=ChatResponse, name="chat")
async def chat_with_crm(message: ChatMessage):
    """
    🤖 **TAS Customer Profile Assistant - Cooperative Bank of Oromia**

    Your intelligent assistant for Target Account Selling (TAS) strategies and customer relationship management!
    Now with natural conversational capabilities - I can chat casually too!

    **TAS-Focused Questions:**
    - "Show me business customers in Addis Ababa"
    - "Which manufacturing companies have low account utilization?"
    - "Find high-potential customers in agriculture sector"
    - "What are our top target accounts this quarter?"
    - "Show me customer acquisition trends by region"
    - "Which customers haven't engaged with us recently?"
    - "List customers with high savings potential"

    **Casual Conversation:**
    - "Hi" → "Hello! How can I help with your TAS targets?"
    - "How are you?" → Friendly response + TAS offer
    - "What can you do?" → Explain TAS capabilities
    - "Thanks" → Professional acknowledgment

    **Features:**
    - ✅ Natural language understanding
    - ✅ Customer profiling and segmentation
    - ✅ Target account identification
    - ✅ Relationship strength analysis
    - ✅ Intelligent caching (5min TTL)
    - ✅ Context-aware follow-up questions
    - ✅ Token-optimized responses
    - ✅ Conversational greetings and chat

    **For TAS Teams:**
    - Customer segmentation by industry/sector
    - High-value account identification
    - Relationship deepening insights
    - Account utilization analysis
    - Customer acquisition strategies
    - Performance tracking and metrics
    - Natural conversation flow
    """
    try:
        # Check if this is a conversational message (greetings, casual chat)
        if is_conversational_message(message.message):
            conversational_response = get_conversational_response(message.message)
            return ChatResponse(**conversational_response)

        # For CRM queries, use the LangChain agent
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
