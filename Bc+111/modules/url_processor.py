from typing import Dict, Any
import asyncio
import aiohttp
from bs4 import BeautifulSoup
import re

class URLProcessor:
    """
    Handles processing of URL inputs to extract text content
    """
    
    async def process(self, url: str) -> Dict[str, Any]:
        """
        Fetch webpage content and extract visible text
        
        Args:
            url: URL to fetch and process
            
        Returns:
            Dict containing input_type and extracted_text
        """
        try:
            # Fetch the webpage content
            content = await self._fetch_url(url)
            
            # Extract text from HTML
            extracted_text = self._extract_text_from_html(content)
            
            return {
                "input_type": "url",
                "extracted_text": extracted_text,
                "source_url": url,
                "text_length": len(extracted_text)
            }
            
        except Exception as e:
            raise Exception(f"Failed to process URL {url}: {str(e)}")
    
    async def _fetch_url(self, url: str) -> str:
        """
        Fetch content from URL asynchronously
        
        Args:
            url: URL to fetch
            
        Returns:
            HTML content as string
        """
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    raise Exception(f"HTTP {response.status}: Failed to fetch URL")
                
                # Try to detect encoding
                content_type = response.headers.get('content-type', '')
                if 'charset=' in content_type:
                    encoding = content_type.split('charset=')[1].split(';')[0]
                else:
                    encoding = 'utf-8'
                
                return await response.text(encoding=encoding)
    
    def _extract_text_from_html(self, html_content: str) -> str:
        """
        Extract visible text from HTML content using BeautifulSoup
        
        Args:
            html_content: Raw HTML content
            
        Returns:
            Extracted text content
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up the text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()


