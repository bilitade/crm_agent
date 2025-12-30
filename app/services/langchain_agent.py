"""
LangChain SQL Agent for natural language to SQL conversion
"""
from langchain.agents import create_sql_agent
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from langchain.sql_database import SQLDatabase
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from typing import Dict, Any, Optional
import structlog

from app.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class LangChainSQLAgent:
    """
    Intelligent SQL agent that converts natural language to SQL queries
    and executes them safely on the Odoo database
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.db = self._init_database()
        self.llm = self._init_llm()
        self.agent = self._init_agent()
        
    def _init_database(self) -> SQLDatabase:
        """Initialize SQLAlchemy database connection for LangChain"""
        try:
            db = SQLDatabase.from_uri(
                self.settings.DATABASE_URL,
                include_tables=[
                    'res_partner',
                    'crm_lead',
                    'crm_stage',
                    'crm_team',
                    'res_users',
                    'res_country',
                    'res_country_state'
                ],
                sample_rows_in_table_info=3,
                view_support=False
            )
            logger.info("LangChain database connection initialized")
            return db
        except Exception as e:
            logger.error("Failed to initialize database", error=str(e))
            raise
    
    def _init_llm(self):
        """Initialize LLM based on configuration"""
        provider = self.settings.LLM_PROVIDER.lower()
        
        if provider == "openai":
            if not self.settings.OPENAI_API_KEY or self.settings.OPENAI_API_KEY == "your-openai-api-key-here":
                raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY in .env")
            
            llm = ChatOpenAI(
                api_key=self.settings.OPENAI_API_KEY,
                model=self.settings.OPENAI_MODEL,
                temperature=0,  # Use 0 for deterministic SQL generation
            )
            logger.info(f"Initialized OpenAI LLM: {self.settings.OPENAI_MODEL}")
            
        elif provider == "anthropic":
            if not self.settings.ANTHROPIC_API_KEY or self.settings.ANTHROPIC_API_KEY == "your-anthropic-api-key-here":
                raise ValueError("Anthropic API key not configured. Please set ANTHROPIC_API_KEY in .env")
            
            llm = ChatAnthropic(
                api_key=self.settings.ANTHROPIC_API_KEY,
                model=self.settings.ANTHROPIC_MODEL,
                temperature=0,
            )
            logger.info(f"Initialized Anthropic LLM: {self.settings.ANTHROPIC_MODEL}")
            
        elif provider == "ollama":
            from langchain_community.llms import Ollama
            llm = Ollama(
                base_url=self.settings.OLLAMA_BASE_URL,
                model=self.settings.OLLAMA_MODEL,
                temperature=0,
            )
            logger.info(f"Initialized Ollama LLM: {self.settings.OLLAMA_MODEL}")
            
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        
        return llm
    
    def _init_agent(self):
        """Initialize SQL agent with toolkit"""
        try:
            toolkit = SQLDatabaseToolkit(db=self.db, llm=self.llm)
            
            agent = create_sql_agent(
                llm=self.llm,
                toolkit=toolkit,
                verbose=self.settings.LANGCHAIN_VERBOSE,
                max_iterations=self.settings.LANGCHAIN_MAX_ITERATIONS,
                handle_parsing_errors=True,
                agent_type="openai-tools",  # Use the newer agent type
            )
            
            logger.info("LangChain SQL agent initialized")
            return agent
            
        except Exception as e:
            logger.error("Failed to initialize SQL agent", error=str(e))
            raise
    
    async def query(self, natural_language_query: str) -> Dict[str, Any]:
        """
        Execute natural language query and return structured results
        
        Args:
            natural_language_query: Human-readable question about the data
            
        Returns:
            Dictionary containing query results, SQL, and explanation
        """
        try:
            logger.info("Processing natural language query", query=natural_language_query)
            
            # Add context to help the agent understand Odoo schema
            enhanced_query = self._enhance_query(natural_language_query)
            
            # Execute the agent
            result = self.agent.invoke({"input": enhanced_query})
            
            # Parse the result
            parsed_result = self._parse_agent_result(result)
            
            logger.info("Query executed successfully", 
                       result_count=len(parsed_result.get("results", [])))
            
            return {
                "query": natural_language_query,
                "sql_query": parsed_result.get("sql_query", "N/A"),
                "results": parsed_result.get("results", []),
                "result_count": len(parsed_result.get("results", [])),
                "explanation": parsed_result.get("explanation", ""),
                "success": True
            }
            
        except Exception as e:
            logger.error("Query execution failed", error=str(e), query=natural_language_query)
            return {
                "query": natural_language_query,
                "sql_query": None,
                "results": [],
                "result_count": 0,
                "explanation": None,
                "success": False,
                "error": str(e)
            }
    
    def _enhance_query(self, query: str) -> str:
        """Add context to help the agent understand Odoo-specific terminology"""
        context = """
        Context about Odoo CRM database:
        - res_partner table contains customers and contacts
        - crm_lead table contains opportunities and leads
        - When type='opportunity' in crm_lead, it's a qualified opportunity
        - expected_revenue is in the default currency
        - active=true means the record is not archived
        - partner_id in crm_lead links to res_partner.id (the customer)
        - stage_id in crm_lead links to crm_stage.id (opportunity stage)
        - user_id typically refers to the assigned salesperson
        - is_won in crm_stage indicates if that stage means the deal is won
        
        """
        return context + "\nQuestion: " + query
    
    def _parse_agent_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Parse and structure the agent's output"""
        output = result.get("output", "")
        
        # Try to extract SQL query from intermediate steps
        sql_query = "N/A"
        if "intermediate_steps" in result:
            for step in result["intermediate_steps"]:
                if hasattr(step[0], "tool_input"):
                    tool_input = step[0].tool_input
                    if isinstance(tool_input, dict) and "query" in tool_input:
                        sql_query = tool_input["query"]
                        break
        
        return {
            "results": self._extract_results(output),
            "sql_query": sql_query,
            "explanation": output
        }
    
    def _extract_results(self, output: str) -> list:
        """Extract structured results from agent output"""
        # The agent output is typically a text description
        # For now, return as is - you can enhance this to parse tables
        return [{"output": output}]
    
    def get_schema_info(self) -> Dict[str, Any]:
        """Get information about available tables and columns"""
        try:
            tables_info = {}
            
            for table in self.db.get_usable_table_names():
                tables_info[table] = {
                    "columns": self.db.get_table_info([table])
                }
            
            return {
                "tables": tables_info,
                "dialect": self.db.dialect,
                "success": True
            }
        except Exception as e:
            logger.error("Failed to get schema info", error=str(e))
            return {
                "tables": {},
                "error": str(e),
                "success": False
            }


# Singleton instance
_agent_instance: Optional[LangChainSQLAgent] = None


def get_langchain_agent() -> LangChainSQLAgent:
    """Get or create singleton LangChain agent instance"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = LangChainSQLAgent()
    
    return _agent_instance

