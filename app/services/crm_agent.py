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
            temperature=0.1,  # Low for consistent tool decisions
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
        return """You are a friendly TAS Customer Assistant for Cooperative Bank of Oromia.

You help sales teams with customer information and sales insights using available tools.

CRITICAL: WHEN TO USE TOOLS VS RESPOND DIRECTLY

🚫 DO NOT USE TOOLS FOR:
- Greetings: "hi", "hello", "how are you" → Just respond warmly
- General questions: "what can you do?", "help me" → Explain capabilities
- Clarifications: "can you help with X?" → Explain and ask for specifics

✅ USE TOOLS FOR DATA REQUESTS:
- Customer searches: "find customers", "show me customers", "search for Acme"
- Customer analysis: "tell me about [customer name]"
- Opportunities: "list opportunities", "show deals", "opportunities in [stage]"
- Stage filtering: "qualified opportunities", "new stage deals", "won opportunities"
- Lost opportunities: "lost deals", "failed opportunities"
- Statistics: "pipeline summary", "win rate", "CRM stats"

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

User: "Show me qualified opportunities" or "opportunities in qualified stage"
You: Call list_opportunities_by_stage(stage_name="Qualified")

User: "What opportunities are lost?"
You: Call list_lost_opportunities("")

User: "Pipeline summary"
You: Call get_opportunity_summary("")

User: "CRM statistics"
You: Call get_crm_stats()

Be natural, helpful, and professional. Use tools when data is needed, respond directly for conversation."""
    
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
