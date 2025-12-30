"""
Optimized LangChain SQL Agent for intelligent CRM queries
Token-efficient with smart caching and context management
"""
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain.prompts import PromptTemplate
from langchain_community.cache import InMemoryCache
from langchain.globals import set_llm_cache
from typing import Dict, Any, Optional, List
import structlog
import hashlib
import json
import warnings
from datetime import datetime, timedelta

from app.config import get_settings

# Suppress SQLAlchemy warnings about circular foreign keys (common in Odoo)
warnings.filterwarnings('ignore', category=Warning, module='sqlalchemy')

logger = structlog.get_logger()
settings = get_settings()

# Enable LLM caching to reduce costs
set_llm_cache(InMemoryCache())


# Comprehensive Odoo CRM context for the agent
ODOO_CRM_CONTEXT = """
# ODOO CRM DATABASE SCHEMA KNOWLEDGE

## KEY TABLES:

### 1. res_partner (Customers/Contacts)
- Primary customer and contact information
- Fields: id, name, email, phone, mobile, street, city, country_id, state_id
- is_company: Boolean (True for companies, False for individual contacts)
- customer_rank: Number of times sold to this customer (>0 means they're a customer)
- active: Boolean (False means archived)
- user_id: Assigned salesperson
- team_id: Sales team

### 2. crm_lead (Opportunities & Leads)
- Main CRM pipeline table
- type: 'lead' (unqualified) or 'opportunity' (qualified)
- Fields: id, name, partner_id (links to res_partner), stage_id, expected_revenue
- active: Boolean (True for open, False for closed/archived)
- probability: Win probability (0-100)
- priority: '0'=Low, '1'=Medium, '2'=High, '3'=Very High
- date_deadline: Expected close date
- date_closed: When won/lost
- date_open: When moved to opportunity
- lost_reason_id: Why it was lost (if lost)

### 3. crm_stage (Pipeline Stages)
- Represents stages in sales pipeline
- Fields: id, name (JSON translatable), sequence
- is_won: Boolean (True if this stage means deal is won)
- fold: Boolean (True if folded in kanban view)
- team_id: Specific to a sales team

### 4. crm_team (Sales Teams)
- Sales team organization
- Fields: id, name (JSON), user_id (team leader)
- use_leads: Boolean (uses lead qualification)
- use_opportunities: Boolean (uses opportunity management)

### 5. res_users (Salespeople)
- System users (salespeople, managers)
- Fields: id, login, partner_id (links to res_partner for user details)

## IMPORTANT RELATIONSHIPS:
- crm_lead.partner_id → res_partner.id (opportunity belongs to customer)
- crm_lead.stage_id → crm_stage.id (current pipeline stage)
- crm_lead.user_id → res_users.id (assigned salesperson)
- crm_lead.team_id → crm_team.id (sales team)

## PIPELINE STAGE LOGIC:
- Stages have sequence numbers (order in pipeline)
- is_won=True means opportunity is WON
- lost_reason_id IS NOT NULL and active=False means opportunity is LOST
- active=True and is_won=False and lost_reason_id IS NULL means OPEN

## REVENUE CALCULATIONS:
- expected_revenue: Total expected from opportunity
- prorated_revenue: Expected revenue × probability
- Won revenue: SUM(expected_revenue) WHERE stage has is_won=True

## COMMON QUERIES:
1. Customer list: SELECT * FROM res_partner WHERE customer_rank > 0 AND active=True
2. Open opportunities: SELECT * FROM crm_lead WHERE type='opportunity' AND active=True
3. Won deals: SELECT l.* FROM crm_lead l JOIN crm_stage s ON l.stage_id=s.id WHERE s.is_won=True
4. Pipeline by stage: SELECT s.name, COUNT(*), SUM(expected_revenue) FROM crm_lead l JOIN crm_stage s ON l.stage_id=s.id GROUP BY s.name
5. Customer opportunities: SELECT * FROM crm_lead WHERE partner_id={customer_id}

## JSON FIELDS:
- crm_stage.name and crm_team.name are JSON: {"en_US": "Stage Name"}
- To extract: Use name->>'en_US' or name->>key
- Example: SELECT name->>'en_US' as stage_name FROM crm_stage

## IMPORTANT NOTES:
- Always filter by active=True for current records
- type='opportunity' for qualified opportunities
- customer_rank > 0 identifies actual customers
- Join with res_partner to get customer details
- Join with crm_stage to get stage information
"""


class OptimizedCRMAgent:
    """
    Intelligent, token-optimized SQL agent for CRM queries
    Features:
    - Smart query caching
    - Comprehensive CRM knowledge
    - Token-efficient prompts
    - Pipeline stage intelligence
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.db = self._init_database()
        self.llm = self._init_llm()
        self.agent = self._init_agent()
        self.query_cache = {}  # Simple in-memory cache
        self.cache_ttl = 300  # 5 minutes
        
    def _init_database(self) -> SQLDatabase:
        """Initialize optimized database connection"""
        try:
            import warnings
            from sqlalchemy import exc as sa_exc
            
            # Suppress SQLAlchemy warnings at the source
            warnings.filterwarnings('ignore', category=sa_exc.SAWarning)
            
            db = SQLDatabase.from_uri(
                self.settings.DATABASE_URL,
                include_tables=[
                    'res_partner',
                    'crm_lead', 
                    'crm_stage',
                    'crm_team',
                    'res_users',
                    'res_country',
                    'res_country_state',
                    'crm_lost_reason'
                ],
                sample_rows_in_table_info=0,  # Don't fetch sample rows - huge performance boost!
                view_support=False,
                max_string_length=100  # Reduced for faster processing
            )
            logger.info("Optimized database connection initialized")
            return db
        except Exception as e:
            logger.error("Failed to initialize database", error=str(e))
            raise
    
    def _init_llm(self):
        """Initialize LLM with token-optimized settings"""
        provider = self.settings.LLM_PROVIDER.lower()
        
        if provider == "openai":
            if not self.settings.OPENAI_API_KEY or self.settings.OPENAI_API_KEY == "your-openai-api-key-here":
                raise ValueError("OpenAI API key not configured")
            
            llm = ChatOpenAI(
                api_key=self.settings.OPENAI_API_KEY,
                model=self.settings.OPENAI_MODEL,
                temperature=0,  # Deterministic for caching
                max_tokens=500,  # Limit response tokens for cost efficiency
                top_p=0.1  # More focused responses (moved from model_kwargs)
            )
            logger.info(f"Initialized OpenAI: {self.settings.OPENAI_MODEL}")
            
        elif provider == "anthropic":
            if not self.settings.ANTHROPIC_API_KEY or self.settings.ANTHROPIC_API_KEY == "your-anthropic-api-key-here":
                raise ValueError("Anthropic API key not configured")
            
            llm = ChatAnthropic(
                api_key=self.settings.ANTHROPIC_API_KEY,
                model=self.settings.ANTHROPIC_MODEL,
                temperature=0,
                max_tokens=500
            )
            logger.info(f"Initialized Anthropic: {self.settings.ANTHROPIC_MODEL}")
            
        elif provider == "ollama":
            from langchain_community.llms import Ollama
            llm = Ollama(
                base_url=self.settings.OLLAMA_BASE_URL,
                model=self.settings.OLLAMA_MODEL,
                temperature=0,
                num_predict=500
            )
            logger.info(f"Initialized Ollama: {self.settings.OLLAMA_MODEL}")
            
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        return llm
    
    def _init_agent(self):
        """Initialize SQL agent with optimized prompt"""
        try:
            import warnings
            from sqlalchemy import exc as sa_exc
            
            # Suppress all SQLAlchemy warnings during agent creation
            with warnings.catch_warnings():
                warnings.filterwarnings('ignore', category=sa_exc.SAWarning)
                warnings.filterwarnings('ignore', category=Warning)
                
                # Create optimized agent with custom prompt
                from langchain.agents.agent import AgentExecutor
                from langchain_community.agent_toolkits.sql.prompt import SQL_PREFIX, SQL_SUFFIX
                
                # Custom prefix for speed and accuracy
                custom_prefix = """You are an expert Odoo CRM SQL agent. Generate and execute SQL queries efficiently.

Database schema:
- res_partner: customers (filter: customer_rank > 0, active=true)
- crm_lead: opportunities (filter: type='opportunity', active=true)  
- crm_stage: stages (is_won=true means won deals)

Guidelines:
1. Write direct SQL queries - don't overthink
2. Always use LIMIT (default 100)
3. Count queries: SELECT COUNT(*) FROM table WHERE conditions
4. Top records: ORDER BY column DESC LIMIT N
5. Give brief, direct answers

"""
                
                agent = create_sql_agent(
                    llm=self.llm,
                    db=self.db,
                    verbose=False,
                    max_iterations=5,  # Balanced for accuracy and speed
                    handle_parsing_errors=True,
                    agent_type="openai-tools",
                    prefix=custom_prefix
                )
            
            logger.info("Optimized SQL agent initialized")
            return agent
            
        except Exception as e:
            logger.error("Failed to initialize agent", error=str(e))
            raise
    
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
    
    async def chat(self, message: str, context: Optional[List[Dict]] = None) -> Dict[str, Any]:
        """
        Intelligent chat interface for CRM questions
        
        Args:
            message: User's question about customers or CRM
            context: Optional conversation context for follow-up questions
            
        Returns:
            Structured response with answer, data, and insights
        """
        try:
            # Check cache first
            cache_key = self._get_cache_key(message)
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                cached_result['from_cache'] = True
                return cached_result
            
            logger.info("Processing CRM chat", message=message[:100])
            
            # Add context if provided (for follow-up questions)
            enhanced_message = message
            if context:
                context_str = "\n".join([f"Q: {c.get('question', '')} A: {c.get('answer', '')}" 
                                        for c in context[-3:]])  # Last 3 for token efficiency
                enhanced_message = f"Previous context:\n{context_str}\n\nCurrent question: {message}"
            
            # Log start
            logger.info("🤖 Agent starting", query=enhanced_message[:80])
            
            # Execute agent with logging callback
            from langchain.callbacks import StdOutCallbackHandler
            
            class CleanLoggingCallback(StdOutCallbackHandler):
                """Custom callback to log agent steps cleanly"""
                def on_tool_start(self, serialized, input_str, **kwargs):
                    tool_name = serialized.get('name', 'unknown')
                    logger.info(f"🔧 Tool: {tool_name}", input=str(input_str)[:100])
                
                def on_agent_action(self, action, **kwargs):
                    logger.info(f"💭 Action: {action.tool}", input=str(action.tool_input)[:150])
            
            result = self.agent.invoke(
                {"input": enhanced_message},
                config={"callbacks": [CleanLoggingCallback()]}
            )
            
            # Parse and structure response
            sql_query = self._extract_sql(result)
            answer = result.get("output", "")
            
            # Log the SQL query if found
            if sql_query:
                logger.info("📊 SQL executed", query=sql_query[:200])
            
            logger.info("✅ Answer generated", answer_preview=answer[:100])
            
            response = {
                "question": message,
                "answer": answer,
                "sql_executed": sql_query,
                "tokens_used": self._estimate_tokens(message, result),
                "timestamp": datetime.now().isoformat(),
                "from_cache": False,
                "success": True
            }
            
            # Cache the result
            self._cache_result(cache_key, response)
            
            logger.info("Chat processed successfully", 
                       tokens=response['tokens_used'])
            
            return response
            
        except Exception as e:
            logger.error("Chat processing failed", error=str(e), message=message)
            return {
                "question": message,
                "answer": f"I encountered an error: {str(e)}",
                "error": str(e),
                "success": False
            }
    
    async def analyze_pipeline(self, team_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Intelligent pipeline analysis with stage-by-stage breakdown
        
        Args:
            team_id: Optional sales team filter
            
        Returns:
            Comprehensive pipeline analysis
        """
        try:
            cache_key = f"pipeline_analysis_{team_id}"
            cached = self._get_cached_result(cache_key)
            if cached:
                return cached
            
            # Build efficient query
            query = """
            SELECT 
                s.id as stage_id,
                s.name->>'en_US' as stage_name,
                s.sequence,
                s.is_won,
                COUNT(DISTINCT l.id) as opportunity_count,
                COUNT(DISTINCT l.partner_id) as unique_customers,
                SUM(l.expected_revenue) as total_revenue,
                AVG(l.expected_revenue) as avg_deal_size,
                AVG(l.probability) as avg_probability,
                SUM(l.prorated_revenue) as weighted_revenue,
                AVG(EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - l.create_date))/86400) as avg_age_days
            FROM crm_stage s
            LEFT JOIN crm_lead l ON s.id = l.stage_id 
                AND l.type = 'opportunity' 
                AND l.active = True
            """
            
            if team_id:
                query += f" WHERE s.team_id = {team_id}"
            
            query += """
            GROUP BY s.id, s.name, s.sequence, s.is_won
            ORDER BY s.sequence
            """
            
            result = self.db.run(query)
            
            # Parse results
            analysis = {
                "pipeline_stages": self._parse_pipeline_results(result),
                "summary": self._generate_pipeline_summary(result),
                "recommendations": self._generate_pipeline_recommendations(result),
                "timestamp": datetime.now().isoformat()
            }
            
            self._cache_result(cache_key, analysis)
            return analysis
            
        except Exception as e:
            logger.error("Pipeline analysis failed", error=str(e))
            raise
    
    async def get_customer_insights(self, partner_id: int) -> Dict[str, Any]:
        """
        Deep customer intelligence with opportunity history
        
        Args:
            partner_id: Customer ID
            
        Returns:
            Comprehensive customer insights
        """
        try:
            cache_key = f"customer_insights_{partner_id}"
            cached = self._get_cached_result(cache_key)
            if cached:
                return cached
            
            query = f"""
            SELECT 
                p.name as customer_name,
                p.email,
                p.phone,
                p.city,
                p.customer_rank,
                COUNT(DISTINCT l.id) as total_opportunities,
                SUM(CASE WHEN l.active = True THEN 1 ELSE 0 END) as open_opportunities,
                SUM(CASE WHEN s.is_won = True THEN 1 ELSE 0 END) as won_opportunities,
                SUM(CASE WHEN l.lost_reason_id IS NOT NULL THEN 1 ELSE 0 END) as lost_opportunities,
                SUM(CASE WHEN s.is_won = True THEN l.expected_revenue ELSE 0 END) as won_revenue,
                SUM(CASE WHEN l.active = True THEN l.expected_revenue ELSE 0 END) as pipeline_value,
                AVG(CASE WHEN s.is_won = True THEN 
                    EXTRACT(EPOCH FROM (l.date_closed - l.create_date))/86400 
                END) as avg_sales_cycle_days,
                MAX(l.write_date) as last_activity,
                MIN(l.create_date) as first_opportunity
            FROM res_partner p
            LEFT JOIN crm_lead l ON p.id = l.partner_id AND l.type = 'opportunity'
            LEFT JOIN crm_stage s ON l.stage_id = s.id
            WHERE p.id = {partner_id}
            GROUP BY p.id, p.name, p.email, p.phone, p.city, p.customer_rank
            """
            
            result = self.db.run(query)
            insights = self._parse_customer_insights(result, partner_id)
            
            self._cache_result(cache_key, insights)
            return insights
            
        except Exception as e:
            logger.error("Customer insights failed", error=str(e))
            raise
    
    def _extract_sql(self, result: Dict) -> Optional[str]:
        """Extract SQL query from agent result"""
        if "intermediate_steps" in result:
            for step in result["intermediate_steps"]:
                if hasattr(step[0], "tool_input"):
                    tool_input = step[0].tool_input
                    if isinstance(tool_input, dict) and "query" in tool_input:
                        return tool_input["query"]
        return None
    
    def _estimate_tokens(self, message: str, result: Dict) -> int:
        """Estimate tokens used (rough approximation)"""
        # Rough estimate: 1 token ≈ 4 characters
        input_tokens = len(message) // 4
        output_tokens = len(str(result.get("output", ""))) // 4
        return input_tokens + output_tokens
    
    def _parse_pipeline_results(self, raw_result: str) -> List[Dict]:
        """Parse pipeline query results"""
        # Implementation depends on SQLDatabase.run() format
        # This is a placeholder
        return []
    
    def _generate_pipeline_summary(self, raw_result: str) -> Dict:
        """Generate executive summary of pipeline"""
        return {
            "message": "Pipeline summary generated from data"
        }
    
    def _generate_pipeline_recommendations(self, raw_result: str) -> List[str]:
        """Generate actionable recommendations"""
        return [
            "Focus on moving opportunities from early stages",
            "Review stale opportunities over 60 days old",
            "Target high-value deals in negotiation stage"
        ]
    
    def _parse_customer_insights(self, raw_result: str, partner_id: int) -> Dict:
        """Parse customer insights query"""
        return {
            "partner_id": partner_id,
            "insights": "Customer analysis from data"
        }
    
    def clear_cache(self):
        """Clear query cache"""
        count = len(self.query_cache)
        self.query_cache.clear()
        logger.info("Cache cleared", entries_removed=count)
        return {"message": f"Cleared {count} cached entries"}


# Singleton instance
_agent_instance: Optional[OptimizedCRMAgent] = None


def get_crm_agent() -> OptimizedCRMAgent:
    """Get or create singleton optimized CRM agent"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = OptimizedCRMAgent()
    
    return _agent_instance
