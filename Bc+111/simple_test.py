#!/usr/bin/env python3
"""
Simple test script for the Text Extraction API
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"

def test_root():
    """Test the root endpoint"""
    print("Testing root endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/")
        response.raise_for_status()
        result = response.json()
        print(f"SUCCESS: {result}")
        return True
    except Exception as e:
        print(f"FAILED: {e}")
        return False

def test_text():
    """Test the /text endpoint"""
    print("Testing /text endpoint...")
    try:
        data = {"text": "Hello, this is a test message!"}
        response = requests.post(f"{BASE_URL}/text", json=data)
        response.raise_for_status()
        result = response.json()
        print(f"SUCCESS: {result}")
        return True
    except Exception as e:
        print(f"FAILED: {e}")
        return False

def test_url():
    """Test the /url endpoint"""
    print("Testing /url endpoint...")
    try:
        data = {"url": "https://httpbin.org/html"}
        response = requests.post(f"{BASE_URL}/url", json=data)
        response.raise_for_status()
        result = response.json()
        print(f"SUCCESS: URL processed, text length: {result.get('text_length', 0)}")
        return True
    except Exception as e:
        print(f"FAILED: {e}")
        return False

def test_image():
    """Test the /image endpoint"""
    print("Testing /image endpoint...")
    try:
        # Create a simple test image
        from PIL import Image, ImageDraw, ImageFont
        
        img = Image.new('RGB', (300, 100), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        draw.text((10, 30), "Test OCR Text", fill='black', font=font)
        
        # Convert to bytes
        import io
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        # Test the endpoint
        files = {"file": ("test.png", img_bytes, "image/png")}
        response = requests.post(f"{BASE_URL}/image", files=files)
        response.raise_for_status()
        result = response.json()
        print(f"SUCCESS: OCR extracted: '{result.get('extracted_text', '')}'")
        return True
        
    except ImportError:
        print("SKIPPED: PIL not available")
        return False
    except Exception as e:
        print(f"FAILED: {e}")
        return False

def main():
    """Run all tests"""
    print("Testing Text Extraction API")
    print("=" * 40)
    
    tests = [
        ("Root endpoint", test_root),
        ("Text processing", test_text),
        ("URL processing", test_url),
        ("Image processing", test_image)
    ]
    
    passed = 0
    total = len(tests)
    
    for name, test_func in tests:
        print(f"\n{name}:")
        if test_func():
            passed += 1
    
    print("\n" + "=" * 40)
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("All tests passed! API is working correctly.")
    else:
        print("Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()

