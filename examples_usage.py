"""
Example usage of the CRM AI Agent API
"""
import requests
import json
from typing import Dict, Any

# Base URL
BASE_URL = "http://localhost:8000/api/v1"


def print_response(title: str, response: requests.Response):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    if response.ok:
        print(json.dumps(response.json(), indent=2, default=str))
    else:
        print(f"Error: {response.text}")
    print()


def example_get_stats():
    """Get overall CRM statistics"""
    response = requests.get(f"{BASE_URL}/stats")
    print_response("Overall CRM Statistics", response)


def example_list_customers(limit: int = 5):
    """List customers"""
    response = requests.get(
        f"{BASE_URL}/customers",
        params={"limit": limit, "active_only": True}
    )
    print_response(f"List of {limit} Customers", response)
    
    # Return first customer ID for other examples
    if response.ok and response.json():
        return response.json()[0]["id"]
    return None


def example_get_customer(partner_id: int):
    """Get detailed customer information"""
    response = requests.get(f"{BASE_URL}/customers/{partner_id}")
    print_response(f"Customer Details (ID: {partner_id})", response)


def example_get_customer_summary(partner_id: int):
    """Get customer summary with statistics"""
    response = requests.get(f"{BASE_URL}/customers/{partner_id}/summary")
    print_response(f"Customer Summary (ID: {partner_id})", response)


def example_ai_summary(partner_id: int):
    """Generate AI-powered customer summary"""
    payload = {
        "partner_id": partner_id,
        "include_opportunities": True,
        "style": "professional"
    }
    
    response = requests.post(
        f"{BASE_URL}/customers/{partner_id}/ai-summary",
        json=payload
    )
    print_response(f"AI-Generated Summary (ID: {partner_id})", response)


def example_list_opportunities(limit: int = 5):
    """List opportunities"""
    response = requests.get(
        f"{BASE_URL}/opportunities",
        params={"limit": limit, "active_only": True}
    )
    print_response(f"List of {limit} Opportunities", response)


def example_opportunity_summary():
    """Get opportunity statistics"""
    response = requests.get(f"{BASE_URL}/opportunities/summary")
    print_response("Opportunity Summary Statistics", response)


def example_natural_language_query(query: str):
    """Execute natural language query"""
    payload = {
        "query": query,
        "max_results": 10
    }
    
    response = requests.post(f"{BASE_URL}/query", json=payload)
    print_response(f"Natural Language Query: '{query}'", response)


def example_get_schema():
    """Get database schema information"""
    response = requests.get(f"{BASE_URL}/query/schema")
    print_response("Database Schema", response)


def run_all_examples():
    """Run all example API calls"""
    
    print("\n" + "="*60)
    print("  ODOO CRM AI AGENT - API EXAMPLES")
    print("="*60)
    
    # 1. Get overall stats
    example_get_stats()
    
    # 2. List customers and get first ID
    customer_id = example_list_customers(limit=3)
    
    if customer_id:
        # 3. Get customer details
        example_get_customer(customer_id)
        
        # 4. Get customer summary
        example_get_customer_summary(customer_id)
        
        # 5. Generate AI summary (requires LLM API key)
        # Uncomment when you have configured your LLM
        # example_ai_summary(customer_id)
    
    # 6. List opportunities
    example_list_opportunities(limit=3)
    
    # 7. Get opportunity summary
    example_opportunity_summary()
    
    # 8. Natural language queries (requires LLM API key)
    # Uncomment when you have configured your LLM
    # example_natural_language_query("Show me customers with more than 3 opportunities")
    # example_natural_language_query("What is the total expected revenue by sales team?")
    
    # 9. Get schema
    # example_get_schema()
    
    print("\n" + "="*60)
    print("  Examples completed!")
    print("="*60)
    print("\nTip: Configure your LLM API key in .env to enable AI features")
    print("Visit http://localhost:8000/docs for interactive API documentation\n")


if __name__ == "__main__":
    try:
        run_all_examples()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("Make sure the service is running:")
        print("  cd crm_ai_agent")
        print("  uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {e}")

