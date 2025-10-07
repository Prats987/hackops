from typing import Dict, Any
import asyncio

class TextProcessor:
    """
    Handles processing of raw text input
    """
    
    async def process(self, text: str) -> Dict[str, Any]:
        """
        Process raw text and return structured JSON
        
        Args:
            text: Raw text input
            
        Returns:
            Dict containing input_type and extracted_text
        """
        # Simulate async processing
        await asyncio.sleep(0.01)
        
        # Clean and process the text
        cleaned_text = self._clean_text(text)
        
        return {
            "input_type": "text",
            "extracted_text": cleaned_text,
            "original_length": len(text),
            "processed_length": len(cleaned_text)
        }
    
    def _clean_text(self, text: str) -> str:
        """
        Clean the input text by removing extra whitespace and normalizing
        
        Args:
            text: Raw text input
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace and normalize line breaks
        cleaned = " ".join(text.split())
        return cleaned.strip()


