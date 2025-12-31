#!/usr/bin/env python3
"""
Quick test script to verify API key authentication works
Run this after starting the FastAPI server
"""
import requests
import os

# Configuration
BASE_URL = "http://localhost:8000"
API_KEY = os.getenv("API_KEY", "test-api-key")

def test_without_api_key():
    """Test request without API key should fail"""
    print("🔍 Testing request without API key...")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 401:
        print("✅ Correctly rejected request without API key")
        return True
    else:
        print(f"❌ Unexpected response: {response.status_code}")
        return False

def test_with_wrong_api_key():
    """Test request with wrong API key should fail"""
    print("🔍 Testing request with wrong API key...")
    headers = {"X-API-Key": "wrong-api-key"}
    response = requests.get(f"{BASE_URL}/health", headers=headers)
    if response.status_code == 401:
        print("✅ Correctly rejected request with wrong API key")
        return True
    else:
        print(f"❌ Unexpected response: {response.status_code}")
        return False

def test_with_correct_api_key():
    """Test request with correct API key should succeed"""
    print(f"🔍 Testing request with correct API key ({API_KEY[:8]}...)...")
    headers = {"X-API-Key": API_KEY}
    response = requests.get(f"{BASE_URL}/health", headers=headers)
    if response.status_code == 200:
        print("✅ Successfully authenticated with correct API key")
        data = response.json()
        print(f"   Response: {data}")
        return True
    else:
        print(f"❌ Unexpected response: {response.status_code}")
        print(f"   Response: {response.text}")
        return False

def main():
    """Run all tests"""
    print("🏦 TAS Customer Profile Assistant - API Key Test")
    print("=" * 55)
    print(f"Testing against: {BASE_URL}")
    print(f"Using API key: {API_KEY[:8]}...")
    print()

    # Run tests
    test1 = test_without_api_key()
    test2 = test_with_wrong_api_key()
    test3 = test_with_correct_api_key()

    print()
    print("📊 Test Results:")
    if test1 and test2 and test3:
        print("✅ All tests passed! API key authentication is working correctly.")
        print()
        print("🎉 Next steps:")
        print("1. Open http://localhost:8000/docs")
        print("2. Click 'Authorize' button (🔓)")
        print(f"3. Enter API key: {API_KEY}")
        print("4. Test endpoints in Swagger UI")
    else:
        print("❌ Some tests failed. Check your API key configuration.")
        print()
        print("🔧 Troubleshooting:")
        print("1. Make sure the server is running: uvicorn app.main:app --reload")
        print("2. Check your .env file has: API_KEY=your-key-here")
        print("3. Verify the API_KEY environment variable is set")

if __name__ == "__main__":
    main()
