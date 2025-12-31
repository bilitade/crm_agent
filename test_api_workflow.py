#!/usr/bin/env python3
"""
Test script for API-based agentic workflow
Tests multi-step customer analysis: search → get profile → summarize
"""
import requests
import json
import os
from datetime import datetime

API_URL = "http://127.0.0.1:8000/api/v1/assistant/"
API_KEY = os.getenv("API_KEY", "")

def test_chat(message: str, description: str):
    """Test a chat message and display results"""
    print(f"\n{'='*80}")
    print(f"TEST: {description}")
    print(f"{'='*80}")
    print(f"Message: '{message}'")
    print(f"Time: {datetime.now().strftime('%H:%M:%S')}")
    print("-" * 80)
    
    headers = {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY
    }
    
    payload = {
        "message": message,
        "context": []
    }
    
    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        print(f"✅ Status: {response.status_code}")
        print(f"\nAnswer:\n{result.get('answer', 'N/A')[:500]}")
        if len(result.get('answer', '')) > 500:
            print("... (truncated)")
        print(f"\nMetadata:")
        print(f"  - Tokens used: {result.get('tokens_used', 0)}")
        print(f"  - Is conversational: {result.get('is_conversational', False)}")
        print(f"  - Tools used: {result.get('tools_used', 'None')}")
        print(f"  - From cache: {result.get('from_cache', False)}")
        
        # Key insight: conversational should be True for greetings
        if result.get('is_conversational'):
            print(f"\n✨ NO API CALLS (conversational response)")
        else:
            print(f"\n📊 API ENDPOINTS CALLED (data request)")
            tools = result.get('tools_used', [])
            if tools:
                print(f"   Tools chain: {' → '.join(tools)}")
            
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None


def main():
    """Run test suite for API-based agentic workflow"""
    print("\n" + "🚀 " * 40)
    print("TESTING API-BASED AGENTIC WORKFLOW")
    print("Multi-step customer analysis workflow")
    print("🚀 " * 40)
    
    # Test 1: Greeting (should NOT call APIs)
    test_chat(
        message="Hello! How are you today?",
        description="Greeting - should respond without API calls"
    )
    
    # Test 2: Capability question (should NOT call APIs)
    test_chat(
        message="What information can you help me with?",
        description="General question - should respond without API calls"
    )
    
    # Test 3: Multi-step customer analysis (SHOULD call search → profile)
    test_chat(
        message="Tell me about Bili's and The Company",
        description="Customer analysis - should call search_contacts then get_contact_profile"
    )
    
    # Test 4: Search customers (SHOULD call search API)
    test_chat(
        message="Show me all customers",
        description="Customer search - should call search_contacts"
    )
    
    # Test 5: Search with filter
    test_chat(
        message="Find customers with 'test' in their name",
        description="Filtered search - should call search_contacts with query"
    )
    
    # Test 6: Opportunity list (SHOULD call opportunities API)
    test_chat(
        message="Show me all open opportunities",
        description="Opportunity query - should call list_opportunities"
    )
    
    # Test 7: Pipeline summary (SHOULD call summary API)
    test_chat(
        message="Give me a pipeline summary",
        description="Pipeline summary - should call get_opportunity_summary"
    )
    
    # Test 8: Complex query - customer with opportunities
    test_chat(
        message="Tell me about customer 1 and their opportunities",
        description="Complex query - should call get_contact_profile and list_opportunities"
    )
    
    print("\n" + "=" * 80)
    print("TEST SUITE COMPLETE")
    print("=" * 80)
    print("\n✅ Expected Results:")
    print("  - Tests 1-2: is_conversational=True, tools_used=None (no API calls)")
    print("  - Test 3: tools_used=[search_contacts, get_contact_profile] (multi-step)")
    print("  - Tests 4-5: tools_used=[search_contacts]")
    print("  - Test 6: tools_used=[list_opportunities]")
    print("  - Test 7: tools_used=[get_opportunity_summary]")
    print("  - Test 8: tools_used=[get_contact_profile, list_opportunities]")
    print("\n🎯 Key Feature: Multi-step workflow for customer analysis!")
    print()


if __name__ == "__main__":
    main()

