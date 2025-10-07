#!/usr/bin/env python3
"""
Test script for the Fact-Check endpoint
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_fact_check():
    """Test the /fact-check endpoint with various claims"""
    print("Testing Fact-Check Endpoint")
    print("=" * 50)
    
    # Test cases with different types of claims
    test_cases = [
        {
            "name": "Common Misinformation",
            "text": "COVID-19 vaccines contain microchips for tracking people"
        },
        {
            "name": "Historical Claim",
            "text": "The moon landing was faked by NASA"
        },
        {
            "name": "Health Claim",
            "text": "Drinking bleach can cure COVID-19"
        },
        {
            "name": "Political Claim",
            "text": "Voter fraud was widespread in the 2020 election"
        },
        {
            "name": "Scientific Claim",
            "text": "Climate change is a hoax created by scientists"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: {test_case['name']}")
        print(f"   Claim: {test_case['text']}")
        
        try:
            data = {"text": test_case['text']}
            response = requests.post(f"{BASE_URL}/fact-check", json=data, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            
            print(f"   Verdict: {result.get('verdict', 'Unknown')}")
            print(f"   Evidence Links: {len(result.get('evidence_links', []))}")
            print(f"   Sources Searched: {', '.join(result.get('sources_searched', []))}")
            
            if result.get('evidence_links'):
                print("   Evidence URLs:")
                for link in result['evidence_links'][:3]:  # Show first 3 links
                    print(f"     - {link}")
            
            if result.get('error'):
                print(f"   Error: {result['error']}")
                
        except requests.exceptions.Timeout:
            print("   TIMEOUT: Request took too long")
        except requests.exceptions.RequestException as e:
            print(f"   ERROR: {e}")
        except Exception as e:
            print(f"   UNEXPECTED ERROR: {e}")
        
        # Add delay between requests to be respectful to the sources
        if i < len(test_cases):
            print("   Waiting 2 seconds before next test...")
            time.sleep(2)
    
    print("\n" + "=" * 50)
    print("Fact-check testing completed!")

def test_empty_input():
    """Test edge cases"""
    print("\nTesting Edge Cases")
    print("-" * 30)
    
    # Test empty text
    try:
        data = {"text": ""}
        response = requests.post(f"{BASE_URL}/fact-check", json=data)
        print(f"Empty text test: Status {response.status_code}")
        if response.status_code == 400:
            print("[SUCCESS] Correctly rejected empty text")
        else:
            print("[ERROR] Should have rejected empty text")
    except Exception as e:
        print(f"Empty text test error: {e}")
    
    # Test whitespace-only text
    try:
        data = {"text": "   "}
        response = requests.post(f"{BASE_URL}/fact-check", json=data)
        print(f"Whitespace-only test: Status {response.status_code}")
        if response.status_code == 400:
            print("[SUCCESS] Correctly rejected whitespace-only text")
        else:
            print("[ERROR] Should have rejected whitespace-only text")
    except Exception as e:
        print(f"Whitespace-only test error: {e}")

def main():
    """Run all fact-check tests"""
    print("Fact-Check API Testing")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            result = response.json()
            print(f"[SUCCESS] Server is running: {result['message']} v{result['version']}")
        else:
            print("[ERROR] Server is not responding properly")
            return
    except requests.exceptions.RequestException:
        print("[ERROR] Server is not running!")
        print("Please start the server first: python main.py")
        return
    
    # Run tests
    test_fact_check()
    test_empty_input()
    
    print("\n" + "=" * 50)
    print("All tests completed!")

if __name__ == "__main__":
    main()

