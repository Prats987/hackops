#!/usr/bin/env python3
"""
Test the fact-check endpoint with different types of claims
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"

def test_claim(text, description):
    """Test a specific claim"""
    print(f"\nTesting: {description}")
    print(f"Claim: {text}")
    print("-" * 50)
    
    try:
        data = {"text": text}
        response = requests.post(f"{BASE_URL}/fact-check", json=data, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ SUCCESS")
            print(f"Verdict: {result.get('verdict', 'Unknown')}")
            print(f"Evidence links: {len(result.get('evidence_links', []))}")
            print(f"Sources searched: {', '.join(result.get('sources_searched', []))}")
            print(f"Total results: {result.get('total_results', 0)}")
            
            if result.get('evidence_links'):
                print("Evidence URLs:")
                for i, link in enumerate(result['evidence_links'][:3], 1):
                    print(f"  {i}. {link}")
            
            if result.get('error'):
                print(f"Error: {result['error']}")
        else:
            print(f"✗ ERROR: HTTP {response.status_code}")
            print(response.text)
            
    except requests.exceptions.Timeout:
        print("✗ TIMEOUT: Request took too long")
    except Exception as e:
        print(f"✗ ERROR: {e}")

def main():
    """Test multiple claims"""
    print("Fact-Check API Testing")
    print("=" * 60)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Server running: {result['message']} v{result['version']}")
        else:
            print("✗ Server not responding")
            return
    except:
        print("✗ Server not running")
        return
    
    # Test different types of claims
    test_cases = [
        {
            "text": "The Earth is flat",
            "description": "Common conspiracy theory"
        },
        {
            "text": "Drinking bleach cures COVID-19",
            "description": "Dangerous health misinformation"
        },
        {
            "text": "The moon landing was fake",
            "description": "Historical conspiracy theory"
        },
        {
            "text": "Climate change is real",
            "description": "Scientific fact"
        },
        {
            "text": "Water boils at 100 degrees Celsius",
            "description": "Basic scientific fact"
        }
    ]
    
    for test_case in test_cases:
        test_claim(test_case["text"], test_case["description"])
    
    print("\n" + "=" * 60)
    print("All tests completed!")

if __name__ == "__main__":
    main()


