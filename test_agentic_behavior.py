#!/usr/bin/env python3
"""
Test script to verify truly agentic behavior
- Greetings should NOT trigger database queries
- Data requests should trigger appropriate tools
"""
import requests
import json
import os
from datetime import datetime

API_URL = "http://127.0.0.1:8000/api/v1/assistant/"
API_KEY = os.getenv("API_KEY", "")  # Add your API key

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
    } if API_KEY else {
        "Content-Type": "application/json"
    }
    
    payload = {
        "message": message,
        "context": []
    }
    
    try:
        response = requests.post(API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        print(f"✅ Status: {response.status_code}")
        print(f"\nAnswer:\n{result.get('answer', 'N/A')}")
        print(f"\nMetadata:")
        print(f"  - Tokens used: {result.get('tokens_used', 0)}")
        print(f"  - Is conversational: {result.get('is_conversational', False)}")
        print(f"  - Tools used: {result.get('tools_used', 'None')}")
        print(f"  - From cache: {result.get('from_cache', False)}")
        
        # Key insight: conversational should be True for greetings
        if result.get('is_conversational'):
            print(f"\n✨ NO DATABASE QUERIES (conversational response)")
        else:
            print(f"\n📊 DATABASE QUERIED (data request)")
            
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return None


def main():
    """Run test suite"""
    print("\n" + "🤖 " * 40)
    print("TESTING AGENTIC BEHAVIOR - CRM Assistant")
    print("🤖 " * 40)
    
    # Test 1: Simple greeting (should NOT query database)
    test_chat(
        message="Hello",
        description="Simple greeting - should respond without tools"
    )
    
    # Test 2: Another greeting variation
    test_chat(
        message="Hi there! How are you?",
        description="Greeting variation - should respond without tools"
    )
    
    # Test 3: Asking about capabilities (should NOT query database)
    test_chat(
        message="What can you do?",
        description="Capability question - should respond without tools"
    )
    
    # Test 4: General help (should NOT query database)
    test_chat(
        message="Can you help me with my sales data?",
        description="General help request - should respond without tools"
    )
    
    # Test 5: Actual data request (SHOULD query database)
    test_chat(
        message="Show me all customers",
        description="Data request - should use query_customers tool"
    )
    
    # Test 6: Opportunity query (SHOULD query database)
    test_chat(
        message="List my open opportunities",
        description="Data request - should use query_opportunities tool"
    )
    
    # Test 7: Pipeline summary (SHOULD query database)
    test_chat(
        message="How's our sales pipeline looking?",
        description="Data request - should use get_pipeline_summary tool"
    )
    
    print("\n" + "=" * 80)
    print("TEST SUITE COMPLETE")
    print("=" * 80)
    print("\n✅ Expected Results:")
    print("  - Tests 1-4: is_conversational=True, tools_used=None (no database hits)")
    print("  - Tests 5-7: is_conversational=False, tools_used=[tool_name] (database queried)")
    print()


if __name__ == "__main__":
    main()

