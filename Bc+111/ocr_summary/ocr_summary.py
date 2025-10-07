"""
OCR Summary Generator using Gemini AI
======================================
Reads OCR extracted text and generates a concise 5-7 line summary using Gemini.

Author: OCR Summary System
Date: 2025-10-06
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

try:
    import google.generativeai as genai
    from dotenv import load_dotenv
except ImportError as e:
    print(f"[ERROR] Missing required package: {e}")
    print("\nPlease install required packages:")
    print("pip install google-generativeai python-dotenv")
    sys.exit(1)


class OCRSummarizer:
    """
    Generate concise summaries from OCR extracted text using Gemini AI.
    """
    
    def __init__(self, gemini_api_key: str, verbose: bool = False):
        """
        Initialize OCR Summarizer with Gemini API.
        
        Args:
            gemini_api_key: Gemini API key
            verbose: Enable verbose output
        """
        self.verbose = verbose
        self.configure_gemini(gemini_api_key)
    
    def configure_gemini(self, api_key: str):
        """Configure Gemini API."""
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            if self.verbose:
                print("[SUCCESS] Gemini API configured successfully")
        except Exception as e:
            print(f"[ERROR] Failed to configure Gemini API: {e}")
            sys.exit(1)
    
    def load_ocr_output(self, ocr_output_path: Path) -> Optional[Dict]:
        """
        Load OCR output JSON file.
        
        Args:
            ocr_output_path: Path to OCR output JSON file
            
        Returns:
            Dictionary with OCR output data or None if failed
        """
        try:
            if not ocr_output_path.exists():
                print(f"[ERROR] OCR output file not found: {ocr_output_path}")
                return None
            
            with open(ocr_output_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if self.verbose:
                print(f"[SUCCESS] Loaded OCR output: {ocr_output_path.name}")
                print(f"   Characters: {data.get('character_count', 0)}")
                print(f"   Lines: {data.get('line_count', 0)}")
            
            return data
            
        except json.JSONDecodeError as e:
            print(f"[ERROR] Invalid JSON in OCR output: {e}")
            return None
        except Exception as e:
            print(f"[ERROR] Error loading OCR output: {e}")
            return None
    
    def generate_summary(self, extracted_text: str) -> str:
        """
        Generate a 5-7 line summary using Gemini AI.
        
        Args:
            extracted_text: Text extracted by OCR
            
        Returns:
            Summary text (5-7 lines)
        """
        prompt = f"""You are a professional document summarizer. Your task is to create a concise, informative summary.

Given the following text extracted from an OCR scan, provide a clear and well-structured summary in EXACTLY 5-7 lines.

Requirements:
- Must be between 5-7 lines (not more, not less)
- Focus on the most important information
- Use clear, professional language
- Maintain key details (names, dates, numbers, key facts)
- Each line should be a complete thought or sentence
- Do not add information not present in the original text

TEXT TO SUMMARIZE:
{extracted_text}

SUMMARY (5-7 lines):"""

        try:
            if self.verbose:
                print("\n[AI] Generating summary with Gemini AI...")
            
            response = self.model.generate_content(prompt)
            summary = response.text.strip()
            
            if self.verbose:
                line_count = len([line for line in summary.split('\n') if line.strip()])
                print(f"[SUCCESS] Summary generated ({line_count} lines)")
            
            return summary
            
        except Exception as e:
            print(f"[ERROR] Error generating summary: {e}")
            return ""
    
    def create_output(self, ocr_data: Dict, summary: str) -> Dict:
        """
        Create structured output with summary.
        
        Args:
            ocr_data: Original OCR output data
            summary: Generated summary
            
        Returns:
            Dictionary with summary output
        """
        # Simple output with only the summary
        output = {
            "summary": summary
        }
        
        return output
    
    def save_output(self, output_data: Dict, output_path: Path) -> bool:
        """
        Save summary output to JSON file.
        
        Args:
            output_data: Dictionary with output data
            output_path: Path to save JSON file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create output directory if it doesn't exist
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Save JSON
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            if self.verbose:
                print(f"[SAVED] Saved summary to: {output_path}")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to save output: {e}")
            return False
    
    def process(self, ocr_output_path: Path, summary_output_path: Path) -> Dict:
        """
        Main processing pipeline: load OCR output, generate summary, save result.
        
        Args:
            ocr_output_path: Path to OCR output JSON
            summary_output_path: Path to save summary JSON
            
        Returns:
            Dictionary with processing results
        """
        print("\n" + "="*70)
        print("[OCR SUMMARY] OCR SUMMARY GENERATOR")
        print("="*70)
        
        # Load OCR output
        print("\n[1]  Loading OCR output...")
        ocr_data = self.load_ocr_output(ocr_output_path)
        
        if not ocr_data:
            return {
                "success": False,
                "error": "Failed to load OCR output"
            }
        
        if not ocr_data.get('success'):
            return {
                "success": False,
                "error": "OCR extraction was not successful"
            }
        
        extracted_text = ocr_data.get('extracted_text', '')
        
        if not extracted_text:
            return {
                "success": False,
                "error": "No text was extracted by OCR"
            }
        
        # Generate summary
        print("[2]  Generating 5-7 line summary...")
        summary = self.generate_summary(extracted_text)
        
        if not summary:
            return {
                "success": False,
                "error": "Failed to generate summary"
            }
        
        # Create output
        print("[3]  Creating output...")
        output = self.create_output(ocr_data, summary)
        
        # Save output
        print("[4]  Saving summary...")
        self.save_output(output, summary_output_path)
        
        print("\n" + "="*70)
        print("[COMPLETE] Summary Generation Complete")
        print("="*70)
        
        # Return with success flag for main() to use
        return {
            "success": True,
            "summary": summary,
            "output_path": str(summary_output_path)
        }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate summary from OCR extracted text using Gemini AI',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--input',
        type=str,
        help='Path to OCR output JSON (default: ../frontend_output/extracted_text.json)',
        default=None
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Path to save summary JSON (default: ../frontend_output/summary.json)',
        default=None
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    # Get Gemini API key
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if not gemini_api_key:
        print("[ERROR] GEMINI_API_KEY not found in environment variables")
        print("   Please set GEMINI_API_KEY in .env file")
        sys.exit(1)
    
    # Determine paths
    script_dir = Path(__file__).parent
    
    if args.input:
        ocr_output_path = Path(args.input)
    else:
        ocr_output_path = script_dir.parent / "frontend_output" / "extracted_text.json"
    
    if args.output:
        summary_output_path = Path(args.output)
    else:
        summary_output_path = script_dir.parent / "frontend_output" / "summary.json"
    
    # Initialize summarizer
    summarizer = OCRSummarizer(gemini_api_key, verbose=args.verbose)
    
    # Process
    result = summarizer.process(ocr_output_path, summary_output_path)
    
    # Print result
    if result.get('success'):
        print("\n" + "="*70)
        print("[SUMMARY] SUMMARY")
        print("="*70)
        print(f"\n{result['summary']}\n")
        print("="*70)
        print(f"\n[SUCCESS] Summary saved to: {summary_output_path}")
        print("="*70 + "\n")
        sys.exit(0)
    else:
        print(f"\n[ERROR] Error: {result.get('error', 'Unknown error')}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
