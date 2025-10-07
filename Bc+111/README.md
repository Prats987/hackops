# Text Extraction API

A FastAPI-based backend API that extracts text from three different input types:
- Raw text
- URLs (web pages)
- Images (using OCR)

## Features

- **Text Processing**: Accepts plain text and returns it in structured JSON format
- **URL Processing**: Fetches web pages and extracts visible text content
- **Image Processing**: Performs OCR on uploaded images using pytesseract
- **Async Endpoints**: All endpoints are asynchronous for better performance
- **Modular Design**: Easy to extend with additional processors

## API Endpoints

### 1. `/text` - Process Raw Text
- **Method**: POST
- **Content-Type**: application/json
- **Body**: `{"text": "Your text here"}`
- **Response**: 
```json
{
  "input_type": "text",
  "extracted_text": "Your text here",
  "original_length": 15,
  "processed_length": 15
}
```

### 2. `/url` - Process URL
- **Method**: POST
- **Content-Type**: application/json
- **Body**: `{"url": "https://example.com"}`
- **Response**:
```json
{
  "input_type": "url",
  "extracted_text": "Extracted text from webpage...",
  "source_url": "https://example.com",
  "text_length": 1234
}
```

### 3. `/image` - Process Image
- **Method**: POST
- **Content-Type**: multipart/form-data
- **Body**: Form data with image file
- **Response**:
```json
{
  "input_type": "image",
  "extracted_text": "Text extracted from image...",
  "filename": "image.jpg",
  "text_length": 567,
  "image_size": [1920, 1080]
}
```

## Installation

### Prerequisites

1. **Python 3.8+**
2. **Tesseract OCR** (required for image processing)

#### Installing Tesseract OCR

**Windows:**
1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install it (default location: `C:\Program Files\Tesseract-OCR\`)
3. Add Tesseract to your PATH or uncomment the line in `modules/image_processor.py`:
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install tesseract-ocr
```

### Setup

1. **Clone or download the project files**

2. **Create a virtual environment:**
```bash
python -m venv venv
```

3. **Activate the virtual environment:**
```bash
# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

4. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the Application

### Development Server
```bash
python main.py
```

The API will be available at: `http://localhost:8000`

### Using Uvicorn directly
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Production Server
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Documentation

Once the server is running, you can access:
- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc documentation**: http://localhost:8000/redoc

## Testing the API

### Using curl

**Test text endpoint:**
```bash
curl -X POST "http://localhost:8000/text" \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello, this is a test message!"}'
```

**Test URL endpoint:**
```bash
curl -X POST "http://localhost:8000/url" \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com"}'
```

**Test image endpoint:**
```bash
curl -X POST "http://localhost:8000/image" \
     -F "file=@path/to/your/image.jpg"
```

### Using Python requests

```python
import requests

# Test text endpoint
response = requests.post(
    "http://localhost:8000/text",
    json={"text": "Hello, this is a test message!"}
)
print(response.json())

# Test URL endpoint
response = requests.post(
    "http://localhost:8000/url",
    json={"url": "https://example.com"}
)
print(response.json())

# Test image endpoint
with open("path/to/image.jpg", "rb") as f:
    response = requests.post(
        "http://localhost:8000/image",
        files={"file": f}
    )
print(response.json())
```

## Project Structure

```
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── modules/               # Modular processors
│   ├── __init__.py
│   ├── text_processor.py  # Handles raw text processing
│   ├── url_processor.py   # Handles URL content extraction
│   └── image_processor.py # Handles OCR image processing
└── README.md              # This file
```

## Error Handling

The API includes comprehensive error handling:
- Invalid file types for image uploads
- Network errors for URL processing
- OCR processing failures
- General server errors

All errors return appropriate HTTP status codes and error messages.

## Extending the API

The modular design makes it easy to add new processors:

1. Create a new processor class in `modules/`
2. Implement the `process()` method
3. Add a new endpoint in `main.py`
4. Import and initialize the processor

Example:
```python
# modules/pdf_processor.py
class PDFProcessor:
    async def process(self, pdf_content: bytes) -> Dict[str, Any]:
        # PDF processing logic
        pass
```

## Performance Notes

- All endpoints are asynchronous for better concurrency
- Image processing uses thread pools to avoid blocking
- URL processing includes timeout handling
- OCR processing is optimized for common image formats

## Troubleshooting

### Common Issues

1. **Tesseract not found**: Make sure Tesseract is installed and in your PATH
2. **Import errors**: Ensure all dependencies are installed via `pip install -r requirements.txt`
3. **Port already in use**: Change the port in `main.py` or kill the process using that port
4. **Image processing fails**: Check that the uploaded file is a valid image format

### Logs

The application logs important events and errors. Check the console output for debugging information.


