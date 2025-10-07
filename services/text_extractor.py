import requests
from bs4 import BeautifulSoup
import pytesseract
from PIL import Image
import io
import base64
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class TextExtractor:
    """
    Service to extract text from various sources (URLs, images)
    """
    
    def __init__(self):
        """Initialize the text extractor"""
        # Configure tesseract path if needed (Windows)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        pass
    
    def extract_from_url(self, url: str) -> Optional[str]:
        """
        Extract text content from a URL
        
        Args:
            url: The URL to extract text from
            
        Returns:
            Extracted text or None if failed
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(['script', 'style', 'nav', 'footer', 'header']):
                script.decompose()
            
            # Get text from article or main content
            article = soup.find('article') or soup.find('main') or soup.find('body')
            
            if article:
                text = article.get_text(separator=' ', strip=True)
            else:
                text = soup.get_text(separator=' ', strip=True)
            
            # Clean up whitespace
            text = ' '.join(text.split())
            
            return text
            
        except Exception as e:
            logger.error(f"Error extracting text from URL {url}: {str(e)}")
            return None
    
    def extract_from_image(self, image_data: str) -> Optional[str]:
        """
        Extract text from image using OCR
        
        Args:
            image_data: Base64 encoded image data
            
        Returns:
            Extracted text or None if failed
        """
        try:
            # Decode base64 image
            if ',' in image_data:
                # Remove data:image/png;base64, prefix if present
                image_data = image_data.split(',')[1]
            
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
            
            # Perform OCR
            text = pytesseract.image_to_string(image)
            
            # Clean up the text
            text = ' '.join(text.split())
            
            return text
            
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            return None
    
    def extract_from_file(self, file_path: str) -> Optional[str]:
        """
        Extract text from an image file
        
        Args:
            file_path: Path to the image file
            
        Returns:
            Extracted text or None if failed
        """
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            text = ' '.join(text.split())
            return text
            
        except Exception as e:
            logger.error(f"Error extracting text from file {file_path}: {str(e)}")
            return None
