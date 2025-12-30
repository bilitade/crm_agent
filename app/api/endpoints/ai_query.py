"""
AI Query endpoints - Natural language to SQL
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any

from app.services.langchain_agent import get_langchain_agent
from app.models.schemas import NaturalLanguageQuery, QueryResult

router = APIRouter(prefix="/query", tags=["AI Query"])


@router.post("/", response_model=QueryResult)
async def natural_language_query(query: NaturalLanguageQuery):
    """
    Execute natural language query against CRM database using LangChain SQL Agent
    
    **Examples:**
    - "Show me all customers from California"
    - "List opportunities with expected revenue over $100,000"
    - "Find customers with more than 5 won opportunities"
    - "What's the average deal size for each sales team?"
    
    The AI agent will:
    1. Convert your question to SQL
    2. Execute the query safely
    3. Return structured results with explanation
    """
    try:
        agent = get_langchain_agent()
        result = await agent.query(query.query)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=400,
                detail=f"Query execution failed: {result.get('error', 'Unknown error')}"
            )
        
        return QueryResult(
            query=result["query"],
            sql_query=result["sql_query"],
            results=result["results"],
            result_count=result["result_count"],
            explanation=result["explanation"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schema", response_model=Dict[str, Any])
def get_database_schema():
    """
    Get information about available database tables and columns
    
    Useful for understanding what data you can query
    """
    try:
        agent = get_langchain_agent()
        return agent.get_schema_info()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

