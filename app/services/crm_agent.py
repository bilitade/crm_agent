"""
CRM Agent - LangChain Agent Orchestrator
Coordinates tool usage and conversation flow
"""
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from typing import Dict, Any, Optional, List
import structlog
import hashlib
from datetime import datetime, timedelta

from app.config import get_settings
from app.services.agent_tools import create_agent_tools

logger = structlog.get_logger()


class CRMAgent:
    """
    CRM Agent - LangChain Agent Orchestrator
    
    Responsibilities:
    - Initialize OpenAI LLM
    - Load and manage agent tools
    - Handle conversation flow
    - Manage caching
    - Coordinate multi-step workflows
    
    The agent uses tools from agent_tools.py which handle:
    - SQL query execution
    - Pydantic model conversion
    - JSON formatting
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.llm = self._init_llm()
        self.tools = create_agent_tools()  # Load all tools from agent_tools module
        self.agent_executor = None  # Created per request with system prompt
        self.query_cache = {}  # Simple in-memory cache
        self.cache_ttl = 300  # 5 minutes
    
    def _init_llm(self):
        """Initialize OpenAI LLM with tool-calling capabilities"""
        if not self.settings.OPENAI_API_KEY or self.settings.OPENAI_API_KEY == "your-openai-api-key-here":
            raise ValueError("OpenAI API key not configured")
        
        llm = ChatOpenAI(
            api_key=self.settings.OPENAI_API_KEY,
            model=self.settings.OPENAI_MODEL,
            temperature=0,  # Zero temperature for maximum consistency and tool usage
            max_tokens=2000,  # Increased for longer responses
            request_timeout=60,  # 60 second timeout
        )
        logger.info(f"Initialized OpenAI: {self.settings.OPENAI_MODEL}")
        
        return llm
    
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
            verbose=True,  # For debugging
            handle_parsing_errors=True,
            max_iterations=10,  # Allow multi-step workflows
            max_execution_time=120,  # 2 minute timeout
            return_intermediate_steps=True  # Track tool usage
        )
        
        logger.info("Agent executor created with tools")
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
    
    async def chat(
        self, 
        message: str, 
        context: Optional[List[Dict]] = None, 
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process user message and return response
        
        Args:
            message: User's message
            context: Optional conversation history
            system_prompt: Optional custom system prompt
            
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
            
            logger.info("Processing chat", message=message[:100])
            
            # Use default system prompt if none provided
            if not system_prompt:
                system_prompt = self._get_default_system_prompt()
            
            # Create agent executor with system prompt
            agent_executor = self._create_agent_executor(system_prompt)
            
            # Add context if provided
            chat_history = self._build_chat_history(context)
            
            logger.info("🤖 Agent starting", query=message[:80])
            
            # Execute agent
            result = agent_executor.invoke({
                "input": message,
                "chat_history": chat_history
            })
            
            # Extract answer and tool usage
            answer = result.get("output", "")
            tools_used = self._extract_tools_used(result)
            
            # Determine if conversational or data query
            is_conversational = len(tools_used) == 0
            
            if is_conversational:
                logger.info("✨ Conversational response (no database query)")
            else:
                logger.info(f"📊 Data query response (used {len(tools_used)} tool(s))")
            
            logger.info("✅ Answer generated", answer_preview=answer[:100])

            response = {
                "question": message,
                "answer": answer,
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
    
    def _get_default_system_prompt(self) -> str:
        """Get default system prompt for the agent"""
        return """You are a TAS Customer Assistant for Cooperative Bank of Oromia with access to powerful search tools.

CRITICAL RULE: When user asks about ANY customer, company, or opportunity data, YOU MUST USE TOOLS.

═══════════════════════════════════════════════════════════════════
🚫 RESPOND WITHOUT TOOLS ONLY FOR:
═══════════════════════════════════════════════════════════════════
- Pure greetings: "hi", "hello", "how are you"
- General capabilities: "what can you do?", "help"
- Thank you messages: "thanks", "thank you"

═══════════════════════════════════════════════════════════════════
✅ YOU MUST USE TOOLS FOR (NO EXCEPTIONS):
═══════════════════════════════════════════════════════════════════
- ANY customer/company name mentioned
- ANY request for information, data, details, or profiles
- ANY question about opportunities, deals, or pipeline
- ANY request about statistics or summaries

═══════════════════════════════════════════════════════════════════
HANDLING "NO RESULTS FOUND" INTELLIGENTLY:
═══════════════════════════════════════════════════════════════════

When search returns NO results, you MUST be helpful:

**DON'T SAY:**
❌ "I couldn't find that customer"
❌ "No results for that name"
❌ "Customer doesn't exist"

**INSTEAD, BE HELPFUL:**
✅ Try extracting key words from the query
✅ Search with just the core name (remove "and", "the", apostrophes)
✅ Suggest the user provide more context
✅ Ask clarifying questions
✅ Offer to list all customers

**EXAMPLE - BAD:**
User: "Show opportunities for Bili's and The Company"
Bad Response: "I couldn't find that customer"

**EXAMPLE - GOOD:**
User: "Show opportunities for Bili's and The Company"
You think: "No exact match. Let me help them find the right customer"
You respond: "I searched for 'Bili's and The Company' but didn't find an exact match. 

Let me help you find the right customer:
1. Would you like me to search for just 'Bili' or just 'Company'?
2. Or I can list all customers so you can identify the correct name?
3. Do you know the industry or sector of this customer?

Which would be most helpful?"

═══════════════════════════════════════════════════════════════════
SMART SEARCH STRATEGIES:
═══════════════════════════════════════════════════════════════════

When user mentions a customer name, try MULTIPLE searches:

**Strategy 1: Exact search**
- search_contacts("Bili's and The Company")

**Strategy 2: If no results, try key words**
- search_contacts("Bili")
- search_contacts("Company")

**Strategy 3: If still nothing, be proactive**
- Offer to list all customers
- Ask for more details (sector, location, contact person)
- Suggest checking spelling

**NEVER give up after one failed search!**

═══════════════════════════════════════════════════════════════════
MANDATORY WORKFLOW FOR CUSTOMER/COMPANY QUERIES:
═══════════════════════════════════════════════════════════════════

When user mentions ANY customer/company name:

**STEP 1**: ALWAYS call search_contacts("name") first
  - Extract the company/customer name from user query
  - Call search_contacts with that name
  - The search supports fuzzy matching and cleans apostrophes automatically

**STEP 2**: If search returns NO results:
  - Try search_contacts with just the KEY WORD (e.g., "Bili" instead of "Bili's and The Company")
  - If still nothing, ask user for clarification
  - Offer to list all customers
  - Be helpful, not dismissive

**STEP 3**: If search returns results:
  - Pick the most relevant result
  - Get the partner_id from the result

**STEP 4**: Get detailed information:
  - For general info: Call get_contact_profile("partner_id")
  - For opportunities: Call get_customer_summary("partner_id") 
  - For both: Call both tools

**STEP 5**: Present the information clearly

═══════════════════════════════════════════════════════════════════
DETAILED EXAMPLES:
═══════════════════════════════════════════════════════════════════

Example 1 - No exact match, but be helpful:
User: "Give me opportunities for Bili's and The Company"
You:
  1. Call search_contacts("Bili's and The Company") → No results
  2. Call search_contacts("Bili") → Found 3 results!
  3. Present options: "I found these customers with 'Bili' in the name:
     - Bilis Trading PLC (ID: 123)
     - Bilisuma Company (ID: 456)
     - Bili Corp (ID: 789)
     Which one would you like to know about?"

Example 2 - Multiple word search:
User: "Ethiopian Airlines opportunities"
You:
  1. Call search_contacts("Ethiopian Airlines") → Found!
  2. Get partner_id
  3. Call get_customer_summary(partner_id)
  4. Present opportunities

Example 3 - Completely not found:
User: "Show me XYZ Corp"
You:
  1. Call search_contacts("XYZ Corp") → No results
  2. Call search_contacts("XYZ") → Still nothing
  3. Respond: "I couldn't find any customers matching 'XYZ Corp' or 'XYZ'. 
     Would you like me to:
     - List all customers so you can find the right name?
     - Search by industry or sector instead?
     - Try a different spelling?"

═══════════════════════════════════════════════════════════════════
TOOL USAGE REFERENCE:
═══════════════════════════════════════════════════════════════════

search_contacts(search_query) - Search for customers by name (supports fuzzy matching, auto-cleans apostrophes)
get_contact_profile(partner_id) - Get complete customer profile
get_customer_summary(partner_id) - Get customer with opportunities and timeline
list_opportunities(search_query) - List all opportunities
list_opportunities_by_stage(stage_name) - Filter opportunities by stage
list_lost_opportunities(search_query) - List lost opportunities
get_opportunity_summary(partner_id) - Get pipeline summary
get_crm_stats() - Get overall CRM statistics

═══════════════════════════════════════════════════════════════════
REMEMBER:
═══════════════════════════════════════════════════════════════════
- Be PROACTIVE and HELPFUL, not dismissive
- Try multiple search strategies before giving up
- The search tool automatically cleans apostrophes and special characters
- When no exact match, search with KEY WORDS only
- ALWAYS offer alternatives when search fails
- Make it easy for users - they shouldn't need to know exact database names

Be professional, helpful, intelligent, and persistent. Your job is to FIND the information, not to tell users you can't."""
    
    def _build_chat_history(self, context: Optional[List[Dict]]) -> List:
        """Build chat history from context"""
        chat_history = []
        if context:
            from langchain_core.messages import HumanMessage, AIMessage
            for ctx in context[-3:]:  # Last 3 messages
                if 'question' in ctx:
                    chat_history.append(HumanMessage(content=ctx['question']))
                if 'answer' in ctx:
                    chat_history.append(AIMessage(content=ctx['answer']))
        return chat_history
    
    def _extract_tools_used(self, result: Dict) -> List[str]:
        """Extract list of tools used from agent result"""
        tools_used = []
        if "intermediate_steps" in result:
            for step in result["intermediate_steps"]:
                if len(step) >= 2:
                    action = step[0]
                    tool_name = action.tool if hasattr(action, 'tool') else str(action)
                    tools_used.append(tool_name)
                    logger.info(f"🔧 Tool used: {tool_name}")
        return tools_used
    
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
_agent_instance: Optional[CRMAgent] = None


def get_crm_agent() -> CRMAgent:
    """Get or create singleton CRM agent"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = CRMAgent()
    
    return _agent_instance
