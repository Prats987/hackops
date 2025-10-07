#!/usr/bin/env python3
"""
Simple test for the Fact-Check endpoint
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"

def test_fact_check_simple():
    """Test the fact-check endpoint with a simple claim"""
    print("Testing Fact-Check Endpoint")
    print("=" * 40)
    
    # Test with a common misinformation claim
    test_text = "COVID-19 vaccines contain microchips for tracking people"
    
    print(f"Testing claim: {test_text}")
    
    try:
        data = {"text": test_text}
        print("Sending request...")
        response = requests.post(f"{BASE_URL}/fact-check", json=data, timeout=30)
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS!")
            print(f"Verdict: {result.get('verdict', 'Unknown')}")
            print(f"Evidence links: {len(result.get('evidence_links', []))}")
            print(f"Sources searched: {', '.join(result.get('sources_searched', []))}")
            
            if result.get('evidence_links'):
                print("Evidence URLs:")
                for i, link in enumerate(result['evidence_links'][:3], 1):
                    print(f"  {i}. {link}")
            
            if result.get('error'):
                print(f"Error: {result['error']}")
                
        else:
            print(f"ERROR: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.Timeout:
        print("TIMEOUT: Request took too long")
    except requests.exceptions.RequestException as e:
        print(f"REQUEST ERROR: {e}")
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}")

def test_root():
    """Test if server is running"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"Server is running: {result['message']} v{result['version']}")
            return True
        else:
            print("Server is not responding properly")
            return False
    except requests.exceptions.RequestException:
        print("Server is not running!")
        return False

def main():
    """Run the test"""
    print("Fact-Check API Test")
    print("=" * 40)
    
    if test_root():
        print()
        test_fact_check_simple()
    
    print("\n" + "=" * 40)
    print("Test completed!")

if __name__ == "__main__":
    main()


