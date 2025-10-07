"""
Simple test script to verify API functionality
Run this after starting the Flask server
"""
import requests
import json

BASE_URL = "http://localhost:5000"


def test_health_check():
    """Test the health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_analyze_text():
    """Test analyzing direct text"""
    print("\n=== Testing Text Analysis ===")
    
    data = {
        "text": "BREAKING NEWS! Scientists discover shocking miracle cure that doctors don't want you to know about! Click here before it's deleted!"
    }
    
    response = requests.post(f"{BASE_URL}/api/analyze", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_fact_check():
    """Test fact check endpoint"""
    print("\n=== Testing Fact Check ===")
    
    data = {
        "query": "COVID-19 vaccines contain microchips",
        "language": "en"
    }
    
    response = requests.post(f"{BASE_URL}/api/fact-check", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_evidence_search():
    """Test evidence search endpoint"""
    print("\n=== Testing Evidence Search ===")
    
    data = {
        "claim": "Climate change is a hoax",
        "max_results": 5
    }
    
    response = requests.post(f"{BASE_URL}/api/evidence/search", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


if __name__ == "__main__":
    print("Starting API Tests...")
    print("Make sure the Flask server is running on http://localhost:5000")
    
    try:
        test_health_check()
        test_analyze_text()
        test_fact_check()
        test_evidence_search()
        
        print("\n✅ All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to server. Is it running?")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
