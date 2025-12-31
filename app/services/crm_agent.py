"""
Truly Agentic CRM Assistant - Uses service layer directly as tools
AI decides when to call services based on user intent
"""
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.tools import Tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from typing import Dict, Any, Optional, List
import structlog
import hashlib
import json
from datetime import datetime, timedelta

from app.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class TrueAgenticCRMAssistant:
    """
    Truly Agentic CRM Assistant - Uses service layer directly as tools
    
    Features:
    - Responds to greetings/conversations without service calls
    - Uses CRM service methods as tools only when user needs data
    - LLM decides which services to call based on user intent
    - Multi-step workflows (e.g., search customer → get full profile)
    - Smart query caching for efficiency
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.llm = self._init_llm()
        self.tools = self._create_tools()
        self.agent_executor = None  # Will be created per request with system prompt
        self.query_cache = {}  # Simple in-memory cache
        self.cache_ttl = 300  # 5 minutes
    
    def _init_llm(self):
        """Initialize LLM with tool-calling capabilities"""
        provider = self.settings.LLM_PROVIDER.lower()
        
        if provider == "openai":
            if not self.settings.OPENAI_API_KEY or self.settings.OPENAI_API_KEY == "your-openai-api-key-here":
                raise ValueError("OpenAI API key not configured")
            
            llm = ChatOpenAI(
                api_key=self.settings.OPENAI_API_KEY,
                model=self.settings.OPENAI_MODEL,
                temperature=0.1,  # Low for consistent tool decisions
                max_tokens=1000,  # Enough for conversations and tool calls
            )
            logger.info(f"Initialized OpenAI for agentic use: {self.settings.OPENAI_MODEL}")
            
        elif provider == "anthropic":
            if not self.settings.ANTHROPIC_API_KEY or self.settings.ANTHROPIC_API_KEY == "your-anthropic-api-key-here":
                raise ValueError("Anthropic API key not configured")
            
            llm = ChatAnthropic(
                api_key=self.settings.ANTHROPIC_API_KEY,
                model=self.settings.ANTHROPIC_MODEL,
                temperature=0.1,
                max_tokens=1000
            )
            logger.info(f"Initialized Anthropic for agentic use: {self.settings.ANTHROPIC_MODEL}")
            
        elif provider == "ollama":
            from langchain_community.llms import Ollama
            llm = Ollama(
                base_url=self.settings.OLLAMA_BASE_URL,
                model=self.settings.OLLAMA_MODEL,
                temperature=0.1,
                num_predict=1000
            )
            logger.info(f"Initialized Ollama for agentic use: {self.settings.OLLAMA_MODEL}")
            
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        return llm
    
    def _create_tools(self) -> List[Tool]:
        """Create agentic tools that call CRM service directly"""
        
        def search_contacts(search_query: str = "") -> str:
            """
            Search for contacts/customers. Returns basic contact list.
            Use this first when user asks about customers or mentions a customer name.
            
            Args:
                search_query: Optional search term (name or email)
                
            Examples:
                - "Find customers" → search_query=""
                - "Search for Acme Corp" → search_query="Acme"
            """
            try:
                logger.info("🔍 Tool: search_contacts", query=search_query)
                
                # Import here to avoid circular dependency
                from app.services.crm_service import CRMService
                from app.database import get_db_sync
                
                db = next(get_db_sync())
                try:
                    service = CRMService(db)
                    result = service.list_customers(
                        skip=0,
                        limit=50,
                        active_only=True,
                        search=search_query if search_query else None
                    )
                    
                    if not result:
                        return "No contacts found."
                    
                    # Format results for LLM
                    contacts = []
                    for contact in result[:20]:  # Limit to 20 for token efficiency
                        contacts.append({
                            "id": contact.id,
                            "name": contact.name,
                            "email": contact.email,
                            "phone": contact.phone,
                            "city": contact.city,
                            "is_company": contact.is_company
                        })
                    
                    return json.dumps(contacts, indent=2)
                finally:
                    db.close()
                
            except Exception as e:
                logger.error("Error in search_contacts", error=str(e))
                return f"Error searching contacts: {str(e)}"
        
        def get_contact_profile(partner_id: str) -> str:
            """
            Get complete profile of a specific contact with all TAS details.
            Use this AFTER search_contacts to get full information about a customer.
            
            Args:
                partner_id: The contact/partner ID from search results (pass as string)
                
            Examples:
                - After finding customer ID 123, call get_contact_profile("123")
            """
            try:
                pid = int(partner_id)
                logger.info("🔍 Tool: get_contact_profile", partner_id=pid)
                
                from app.services.crm_service import CRMService
                from app.database import get_db_sync
                
                db = next(get_db_sync())
                try:
                    service = CRMService(db)
                    result = service.get_customer_tas(pid)
                    
                    if not result:
                        return f"Customer {partner_id} not found."
                    
                    # Format comprehensive profile for LLM
                    profile = {
                        "basic_info": {
                            "id": result.id,
                            "name": result.name,
                            "email": result.email,
                            "phone": result.phone,
                            "mobile": result.mobile,
                            "city": result.city,
                            "is_company": result.is_company
                        },
                        "personal_profile": {
                            "age": result.age,
                            "gender": result.gender,
                            "education": result.highest_education_level,
                            "marital_status": result.marital_status
                        },
                        "employment": {
                            "occupation": result.occupation_job_title,
                            "employer": result.employer_name,
                            "income_range": result.monthly_income_range
                        },
                        "business_info": {
                            "business_name": result.business_trading_name,
                            "sector": result.sector_of_business,
                            "industry": result.industry_category,
                            "turnover_range": result.annual_sales_turnover_range,
                            "employees": result.number_of_employees
                        },
                        "banking_relationship": {
                            "current_bank": result.major_bank_used_currently,
                            "satisfaction": result.level_of_satisfaction,
                            "digital_usage": result.digital_banking_usage_level
                        },
                        "intelligence": {
                            "competitive_advantage": result.competitive_advantage,
                            "key_challenges": result.key_business_challenges,
                            "opportunities_for_coopbank": result.opportunities_for_coopbank
                        }
                    }
                    
                    return json.dumps(profile, indent=2)
                finally:
                    db.close()
                
            except Exception as e:
                logger.error("Error in get_contact_profile", error=str(e))
                return f"Error getting contact profile: {str(e)}"
        
        def list_opportunities(partner_id: str = "") -> str:
            """
            List sales opportunities. Can optionally filter by customer.
            
            Args:
                partner_id: Optional customer ID to filter opportunities (empty for all)
            """
            try:
                pid = int(partner_id) if partner_id else None
                logger.info("🔍 Tool: list_opportunities", partner_id=pid)
                
                from app.services.crm_service import CRMService
                from app.database import get_db_sync
                
                db = next(get_db_sync())
                try:
                    service = CRMService(db)
                    result = service.list_opportunities(
                        partner_id=pid,
                        active_only=True,
                        skip=0,
                        limit=50
                    )
                    
                    if not result:
                        return "No opportunities found."
                    
                    # Format results
                    opps = []
                    for opp in result[:20]:
                        opps.append({
                            "id": opp.id,
                            "name": opp.name,
                            "partner_name": opp.partner_name,
                            "stage": opp.stage_name,
                            "expected_revenue": float(opp.expected_revenue) if opp.expected_revenue else 0,
                            "probability": float(opp.probability) if opp.probability else 0
                        })
                    
                    return json.dumps(opps, indent=2)
                finally:
                    db.close()
                
            except Exception as e:
                logger.error("Error in list_opportunities", error=str(e))
                return f"Error listing opportunities: {str(e)}"
        
        def get_opportunity_summary(partner_id: str = "") -> str:
            """
            Get aggregated opportunity statistics and pipeline summary.
            
            Args:
                partner_id: Optional customer ID for customer-specific summary (empty for all)
            """
            try:
                pid = int(partner_id) if partner_id else None
                logger.info("🔍 Tool: get_opportunity_summary", partner_id=pid)
                
                from app.services.crm_service import CRMService
                from app.database import get_db_sync
                
                db = next(get_db_sync())
                try:
                    service = CRMService(db)
                    result = service.get_opportunity_summary(partner_id=pid)
                    
                    summary = {
                        "total_opportunities": result.total_opportunities,
                        "open_opportunities": result.open_opportunities,
                        "won_opportunities": result.won_opportunities,
                        "lost_opportunities": result.lost_opportunities,
                        "total_expected_revenue": float(result.total_expected_revenue) if result.total_expected_revenue else 0,
                        "total_won_revenue": float(result.total_won_revenue) if result.total_won_revenue else 0,
                        "win_rate": float(result.win_rate) if result.win_rate else 0,
                        "average_deal_size": float(result.average_deal_size) if result.average_deal_size else 0
                    }
                    
                    return json.dumps(summary, indent=2)
                finally:
                    db.close()
                
            except Exception as e:
                logger.error("Error in get_opportunity_summary", error=str(e))
                return f"Error getting opportunity summary: {str(e)}"
        
        # Create LangChain tools
        tools = [
            Tool(
                name="search_contacts",
                func=search_contacts,
                description="Search for contacts/customers by name or email. Returns basic list with IDs. Use this FIRST when user asks about customers or mentions a customer name."
            ),
            Tool(
                name="get_contact_profile",
                func=get_contact_profile,
                description="Get complete profile of a specific contact including personal info, business details, banking relationships. Use AFTER search_contacts to get detailed information. Requires partner_id as string (e.g., '123')."
            ),
            Tool(
                name="list_opportunities",
                func=list_opportunities,
                description="List sales opportunities. Can filter by customer ID. Use when user asks about deals, opportunities, or pipeline. Pass partner_id as string (e.g., '123') to filter by customer, or empty string for all."
            ),
            Tool(
                name="get_opportunity_summary",
                func=get_opportunity_summary,
                description="Get aggregated opportunity statistics including win rate, revenue, and pipeline summary. Pass partner_id as string (e.g., '123') for customer-specific summary, or empty string for overall summary."
            )
        ]
        
        logger.info(f"Created {len(tools)} service-based agentic tools")
        return tools
    
    def _create_agent_executor(self, system_prompt: str) -> AgentExecutor:
        """Create agent executor with tools and system prompt"""
        
        # Create prompt template with system message and chat history
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ])
        
        # Create tool-calling agent
        agent = create_tool_calling_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create agent executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,  # For debugging tool calls
            handle_parsing_errors=True,
            max_iterations=10,  # Allow multiple tool calls for multi-step workflows
            return_intermediate_steps=True  # To track tool usage
        )
        
        logger.info("Agent executor created with API endpoint tools")
        return agent_executor
    
    def _get_cache_key(self, query: str) -> str:
        """Generate cache key for query"""
        return hashlib.md5(query.lower().strip().encode()).hexdigest()
    
    def _get_cached_result(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached result if valid"""
        if cache_key in self.query_cache:
            cached_data = self.query_cache[cache_key]
            if datetime.now() - cached_data['timestamp'] < timedelta(seconds=self.cache_ttl):
                logger.info("Cache hit", cache_key=cache_key[:8])
                return cached_data['result']
            else:
                # Expired
                del self.query_cache[cache_key]
        return None
    
    def _cache_result(self, cache_key: str, result: Dict[str, Any]):
        """Cache query result"""
        self.query_cache[cache_key] = {
            'result': result,
            'timestamp': datetime.now()
        }
        logger.info("Result cached", cache_key=cache_key[:8])
    
    async def chat(self, message: str, context: Optional[List[Dict]] = None, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """
        Truly agentic chat interface - Only queries database when user needs data
        
        Args:
            message: User's message (can be greeting, question, or data request)
            context: Optional conversation context
            system_prompt: System instructions for the agent
            
        Returns:
            Structured response with answer and metadata
        """
        try:
            # Check cache first
            cache_key = self._get_cache_key(message)
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                cached_result['from_cache'] = True
                return cached_result
            
            logger.info("Processing agentic chat", message=message[:100])
            
            # Use default system prompt if none provided
            if not system_prompt:
                system_prompt = """You are a friendly TAS Customer Assistant for Cooperative Bank of Oromia.

You help sales teams with customer information and sales insights using available tools.

CRITICAL: WHEN TO USE TOOLS VS RESPOND DIRECTLY

🚫 DO NOT USE TOOLS FOR:
- Greetings: "hi", "hello", "how are you" → Just respond warmly
- General questions: "what can you do?", "help me" → Explain capabilities
- Clarifications: "can you help with X?" → Explain and ask for specifics

✅ USE TOOLS FOR DATA REQUESTS:
- Customer searches: "find customers", "show me customers", "search for Acme"
- Customer analysis: "tell me about [customer name]"
- Opportunities: "list opportunities", "show deals"
- Statistics: "pipeline summary", "win rate"

MULTI-STEP WORKFLOW FOR CUSTOMER ANALYSIS:
When user asks about a specific customer (e.g., "Tell me about Acme Corp"):
1. FIRST: Call search_contacts with the customer name
2. THEN: From results, get the partner_id
3. FINALLY: Call get_contact_profile with that partner_id
4. Summarize the profile in a business-friendly way

EXAMPLES:

User: "Hello"
You: Respond warmly WITHOUT tools

User: "Find customers"
You: Call search_contacts("")

User: "Tell me about ETHIOP telecom"
You: 
- Step 1: Call search_contacts("ETHIOP telecom")
- Step 2: Get partner_id from results (e.g., 6)
- Step 3: Call get_contact_profile("6")
- Step 4: Summarize the detailed profile

User: "Show opportunities"
You: Call list_opportunities("")

User: "Pipeline summary"
You: Call get_opportunity_summary("")

Be natural, helpful, and professional. Use tools when data is needed, respond directly for conversation."""

            # Create agent executor with system prompt
            agent_executor = self._create_agent_executor(system_prompt)
            
            # Add context if provided
            chat_history = []
            if context:
                for ctx in context[-3:]:  # Last 3 messages
                    from langchain_core.messages import HumanMessage, AIMessage
                    if 'question' in ctx:
                        chat_history.append(HumanMessage(content=ctx['question']))
                    if 'answer' in ctx:
                        chat_history.append(AIMessage(content=ctx['answer']))
            
            logger.info("🤖 Agent starting", query=message[:80])
            
            # Execute agent
            result = agent_executor.invoke({
                "input": message,
                "chat_history": chat_history
            })
            
            # Extract answer and tool usage
            answer = result.get("output", "")
            tools_used = []
            sql_queries = []
            
            # Check if any tools were used
            if "intermediate_steps" in result:
                for step in result["intermediate_steps"]:
                    if len(step) >= 2:
                        action = step[0]
                        tool_name = action.tool if hasattr(action, 'tool') else str(action)
                        tools_used.append(tool_name)
                        logger.info(f"🔧 Tool used: {tool_name}")
            
            # Determine if this was conversational (no tools) or data query
            is_conversational = len(tools_used) == 0
            
            if is_conversational:
                logger.info("✨ Conversational response (no database query)")
            else:
                logger.info(f"📊 Data query response (used {len(tools_used)} tool(s))")
            
            logger.info("✅ Answer generated", answer_preview=answer[:100])

            response = {
                "question": message,
                "answer": answer,
                "sql_executed": None,  # Hide SQL from users
                "tools_used": tools_used if tools_used else None,
                "tokens_used": self._estimate_tokens(message, answer),
                "timestamp": datetime.now().isoformat(),
                "from_cache": False,
                "is_conversational": is_conversational,
                "success": True
            }
            
            # Cache the result
            self._cache_result(cache_key, response)
            
            logger.info("Chat processed successfully", 
                       tokens=response['tokens_used'],
                       conversational=is_conversational)
            
            return response
            
        except Exception as e:
            logger.error("Chat processing failed", error=str(e), message=message)
            return {
                "question": message,
                "answer": f"I encountered an error: {str(e)}",
                "error": str(e),
                "success": False
            }
    
    def _estimate_tokens(self, message: str, answer: str) -> int:
        """Estimate tokens used (rough approximation)"""
        # Rough estimate: 1 token ≈ 4 characters
        input_tokens = len(message) // 4
        output_tokens = len(answer) // 4
        return input_tokens + output_tokens
    
    def clear_cache(self):
        """Clear query cache"""
        count = len(self.query_cache)
        self.query_cache.clear()
        logger.info("Cache cleared", entries_removed=count)
        return {"message": f"Cleared {count} cached entries"}


# Singleton instance
_agent_instance: Optional[TrueAgenticCRMAssistant] = None


def get_crm_agent() -> TrueAgenticCRMAssistant:
    """Get or create singleton agentic CRM assistant"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = TrueAgenticCRMAssistant()
    
    return _agent_instance

