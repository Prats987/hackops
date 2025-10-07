from typing import Dict, Any
import asyncio
import io
from PIL import Image
import pytesseract
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ImageProcessor:
    """
    Handles processing of image files using OCR
    """
    
    def __init__(self):
        """
        Initialize the image processor
        """
        # Configure pytesseract for Windows
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    async def process(self, image_content: bytes, filename: str = None) -> Dict[str, Any]:
        """
        Process image file and extract text using OCR
        
        Args:
            image_content: Raw image file content as bytes
            filename: Original filename (optional)
            
        Returns:
            Dict containing input_type and extracted_text
        """
        try:
            # Convert bytes to PIL Image
            image = await self._bytes_to_image(image_content)
            
            # Perform OCR
            extracted_text = await self._perform_ocr(image)
            
            return {
                "input_type": "image",
                "extracted_text": extracted_text,
                "filename": filename,
                "text_length": len(extracted_text),
                "image_size": image.size
            }
            
        except Exception as e:
            logger.error(f"Error processing image: {str(e)}")
            raise Exception(f"Failed to process image: {str(e)}")
    
    async def _bytes_to_image(self, image_content: bytes) -> Image.Image:
        """
        Convert bytes to PIL Image object
        
        Args:
            image_content: Raw image file content as bytes
            
        Returns:
            PIL Image object
        """
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, 
            lambda: Image.open(io.BytesIO(image_content))
        )
    
    async def _perform_ocr(self, image: Image.Image) -> str:
        """
        Perform OCR on the image using pytesseract
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text from the image
        """
        try:
            # Convert image to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Run OCR in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            text = await loop.run_in_executor(
                None,
                lambda: pytesseract.image_to_string(image, lang='eng')
            )
            
            # Clean up the extracted text
            cleaned_text = self._clean_ocr_text(text)
            
            return cleaned_text
            
        except Exception as e:
            logger.error(f"OCR processing failed: {str(e)}")
            raise Exception(f"OCR processing failed: {str(e)}")
    
    def _clean_ocr_text(self, text: str) -> str:
        """
        Clean OCR extracted text
        
        Args:
            text: Raw OCR text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace and normalize
        lines = text.split('\n')
        cleaned_lines = [line.strip() for line in lines if line.strip()]
        
        # Join lines and clean up
        cleaned_text = ' '.join(cleaned_lines)
        
        # Remove excessive whitespace
        import re
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        
        return cleaned_text.strip()
