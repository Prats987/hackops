#!/usr/bin/env python3
"""
Example usage of the Text Extraction API
This script demonstrates how to use each endpoint
"""

import requests
import json

# API configuration
API_BASE_URL = "http://localhost:8000"

def example_text_processing():
    """Example: Process raw text"""
    print("📝 Example: Processing raw text")
    print("-" * 40)
    
    text_data = {
        "text": "This is an example of raw text processing. The API will clean and return this text in a structured format."
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/text", json=text_data)
        response.raise_for_status()
        
        result = response.json()
        print(f"Input: {text_data['text']}")
        print(f"Output: {json.dumps(result, indent=2)}")
        print()
        
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        print()

def example_url_processing():
    """Example: Process URL content"""
    print("🌐 Example: Processing URL content")
    print("-" * 40)
    
    url_data = {
        "url": "https://httpbin.org/html"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/url", json=url_data)
        response.raise_for_status()
        
        result = response.json()
        print(f"URL: {url_data['url']}")
        print(f"Extracted text length: {result['text_length']} characters")
        print(f"Preview: {result['extracted_text'][:200]}...")
        print()
        
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        print()

def example_image_processing():
    """Example: Process image with OCR"""
    print("🖼️ Example: Processing image with OCR")
    print("-" * 40)
    
    # Create a simple test image
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Create image with text
        img = Image.new('RGB', (500, 150), color='white')
        draw = ImageDraw.Draw(img)
        
        # Add text to image
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        draw.text((20, 50), "Hello OCR World!", fill='black', font=font)
        draw.text((20, 80), "This text should be extracted.", fill='black', font=font)
        
        # Convert to bytes
        import io
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        # Send to API
        files = {"file": ("example_image.png", img_bytes, "image/png")}
        response = requests.post(f"{API_BASE_URL}/image", files=files)
        response.raise_for_status()
        
        result = response.json()
        print(f"Image processed successfully!")
        print(f"Extracted text: {result['extracted_text']}")
        print(f"Image size: {result['image_size']}")
        print()
        
    except ImportError:
        print("PIL not available. Install with: pip install Pillow")
        print()
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        print()

def example_batch_processing():
    """Example: Process multiple inputs"""
    print("📦 Example: Batch processing")
    print("-" * 40)
    
    # Process multiple text inputs
    texts = [
        "First document content here.",
        "Second document with different content.",
        "Third document for batch processing."
    ]
    
    results = []
    for i, text in enumerate(texts, 1):
        try:
            response = requests.post(f"{API_BASE_URL}/text", json={"text": text})
            response.raise_for_status()
            result = response.json()
            results.append(result)
            print(f"Document {i}: {result['extracted_text']}")
        except requests.exceptions.RequestException as e:
            print(f"Document {i} failed: {e}")
    
    print(f"\nProcessed {len(results)} documents successfully!")
    print()

def main():
    """Run all examples"""
    print("🚀 Text Extraction API Examples")
    print("=" * 50)
    print()
    
    # Check if server is running
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        print("✅ Server is running!")
        print()
    except requests.exceptions.RequestException:
        print("❌ Server is not running!")
        print("Please start the server first: python main.py")
        return
    
    # Run examples
    example_text_processing()
    example_url_processing()
    example_image_processing()
    example_batch_processing()
    
    print("=" * 50)
    print("✨ Examples completed!")

if __name__ == "__main__":
    main()


