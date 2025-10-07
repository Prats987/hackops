from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl
import asyncio
from typing import Optional

from modules.text_processor import TextProcessor
from modules.url_processor import URLProcessor
from modules.image_processor import ImageProcessor
from modules.fact_check_processor import FactCheckProcessor

app = FastAPI(
    title="Text Extraction & Fact-Check API",
    description="API for extracting text from raw text, URLs, and images, plus fact-checking capabilities",
    version="1.1.0"
)

# Initialize processors
text_processor = TextProcessor()
url_processor = URLProcessor()
image_processor = ImageProcessor()
fact_check_processor = FactCheckProcessor()

class TextRequest(BaseModel):
    text: str

class URLRequest(BaseModel):
    url: HttpUrl

class FactCheckRequest(BaseModel):
    text: str

@app.get("/")
async def root():
    return {"message": "Text Extraction & Fact-Check API", "version": "1.1.0"}

@app.post("/text")
async def process_text(request: TextRequest):
    """
    Process raw text input and return it in JSON format
    """
    try:
        result = await text_processor.process(request.text)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing text: {str(e)}")

@app.post("/url")
async def process_url(request: URLRequest):
    """
    Fetch webpage content and extract visible text
    """
    try:
        result = await url_processor.process(str(request.url))
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing URL: {str(e)}")

@app.post("/image")
async def process_image(file: UploadFile = File(...)):
    """
    Upload an image file and extract text using OCR
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read file content
        content = await file.read()
        result = await image_processor.process(content, file.filename)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.post("/fact-check")
async def fact_check_text(request: FactCheckRequest):
    """
    Fact-check text using multiple online sources
    """
    try:
        # Validate input
        if not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        # Process fact-checking
        result = await fact_check_processor.process(request.text)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fact-checking text: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

