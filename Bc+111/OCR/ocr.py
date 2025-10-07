"""
Advanced OCR Text Extraction System
====================================
Automatically detects and extracts text from images in the frontend_input directory.
Supports multiple image formats and outputs structured JSON results.

Author: OCR System
Date: 2025-10-06
"""

import json
import sys
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple, Any
import logging

try:
    import pytesseract
    from PIL import Image, ImageEnhance, ImageFilter
    
    # Configure Tesseract path for Windows (common installation locations)
    # Uncomment and modify if Tesseract is not in PATH
    if sys.platform == 'win32':
        possible_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            r'C:\Tesseract-OCR\tesseract.exe',
        ]
        for path in possible_paths:
            if Path(path).exists():
                pytesseract.pytesseract.tesseract_cmd = path
                break
    
except ImportError as e:
    print(f"[ERROR] Missing required package: {e}")
    print("\nPlease install required packages:")
    print("pip install pytesseract Pillow")
    sys.exit(1)


class OCRProcessor:
    """
    OCR text extraction processor with image preprocessing and error handling.
    """
    
    # Supported image extensions
    SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}
    
    def __init__(self, tesseract_lang: str = 'eng', verbose: bool = False):
        """
        Initialize OCR processor.
        
        Args:
            tesseract_lang: Tesseract language code (default: 'eng' for English)
            verbose: Enable verbose logging
        """
        self.tesseract_lang = tesseract_lang
        self.verbose = verbose
        self._setup_logging()
        
    def _setup_logging(self):
        """Configure logging based on verbosity setting."""
        level = logging.DEBUG if self.verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        self.logger = logging.getLogger(__name__)
    
    def find_image(self, input_dir: Path) -> Optional[Path]:
        """
        Find the first image file starting with 'img' in the input directory.
        
        Args:
            input_dir: Directory path to search for images
            
        Returns:
            Path to found image file, or None if not found
        """
        self.logger.info(f"[SEARCH] Searching for images in: {input_dir}")
        
        if not input_dir.exists():
            self.logger.error(f"[ERROR] Directory not found: {input_dir}")
            return None
        
        # Search for image files (case-insensitive)
        for ext in self.SUPPORTED_EXTENSIONS:
            # Try both lowercase and uppercase extensions
            for pattern in [f"img*{ext}", f"img*{ext.upper()}", f"IMG*{ext}", f"IMG*{ext.upper()}"]:
                matches = list(input_dir.glob(pattern))
                if matches:
                    image_path = matches[0]
                    self.logger.info(f"[SUCCESS] Found image: {image_path.name}")
                    return image_path
        
        self.logger.warning("[WARNING]  No image file starting with 'img' found")
        return None
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image to improve OCR accuracy.
        
        Args:
            image: PIL Image object
            
        Returns:
            Preprocessed PIL Image object
        """
        self.logger.debug("[PREPROCESS] Preprocessing image...")
        
        try:
            # Convert to RGB if necessary
            if image.mode not in ('RGB', 'L'):
                self.logger.debug(f"Converting from {image.mode} to RGB")
                image = image.convert('RGB')
            
            # Convert to grayscale for better OCR
            if image.mode != 'L':
                self.logger.debug("Converting to grayscale")
                image = image.convert('L')
            
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(2.0)
            self.logger.debug("Enhanced contrast")
            
            # Apply slight sharpening
            image = image.filter(ImageFilter.SHARPEN)
            self.logger.debug("Applied sharpening filter")
            
            # Resize if image is too small (minimum 300 DPI equivalent)
            min_dimension = 1000
            if min(image.size) < min_dimension:
                scale_factor = min_dimension / min(image.size)
                new_size = (int(image.size[0] * scale_factor), int(image.size[1] * scale_factor))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
                self.logger.debug(f"Resized image to {new_size}")
            
            return image
            
        except Exception as e:
            self.logger.warning(f"[WARNING]  Preprocessing failed: {e}. Using original image.")
            return image
    
    def extract_text(self, image_path: Path, preprocess: bool = True) -> Tuple[bool, str, Optional[str]]:
        """
        Extract text from image using Tesseract OCR.
        
        Args:
            image_path: Path to image file
            preprocess: Apply image preprocessing for better accuracy
            
        Returns:
            Tuple of (success, extracted_text, error_message)
        """
        try:
            self.logger.info(f"[OPEN] Opening image: {image_path.name}")
            
            # Open image
            image = Image.open(image_path)
            self.logger.debug(f"Image size: {image.size}, Mode: {image.mode}")
            
            # Preprocess if enabled
            if preprocess:
                image = self.preprocess_image(image)
            
            # Configure Tesseract
            custom_config = r'--oem 3 --psm 6'  # OEM 3: Default, PSM 6: Assume uniform block of text
            
            self.logger.info("[OCR] Running OCR extraction...")
            
            # Extract text
            text = pytesseract.image_to_string(
                image,
                lang=self.tesseract_lang,
                config=custom_config
            )
            
            # Clean up extracted text
            text = text.strip()
            
            if not text:
                self.logger.warning("[WARNING]  No text detected in image")
                return True, "", None
            
            self.logger.info(f"[SUCCESS] Successfully extracted {len(text)} characters")
            return True, text, None
            
        except pytesseract.TesseractNotFoundError:
            error_msg = "Tesseract OCR is not installed or not in PATH. Please install Tesseract OCR."
            self.logger.error(f"[ERROR] {error_msg}")
            return False, "", error_msg
            
        except PermissionError as e:
            error_msg = f"Permission denied when accessing image: {e}"
            self.logger.error(f"[ERROR] {error_msg}")
            return False, "", error_msg
            
        except Exception as e:
            error_msg = f"OCR extraction failed: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return False, "", error_msg
    
    def create_output_json(self, success: bool, filename: str = "", 
                          extracted_text: str = "", error: Optional[str] = None) -> Dict[str, Any]:
        """
        Create structured JSON output.
        
        Args:
            success: Whether OCR was successful
            filename: Name of processed image file
            extracted_text: Extracted text content
            error: Error message if any
            
        Returns:
            Dictionary with structured output
        """
        output = {
            "success": success,
            "filename": filename,
            "extracted_text": extracted_text,
            "timestamp": datetime.now().isoformat(),
            "character_count": len(extracted_text) if success else 0,
            "line_count": len(extracted_text.splitlines()) if success and extracted_text else 0
        }
        
        if error:
            output["error"] = error
        
        return output
    
    def save_output(self, output_data: Dict[str, Any], output_path: Path) -> bool:
        """
        Save JSON output to file.
        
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
            
            self.logger.info(f"[SAVED] Saved output to: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"[ERROR] Failed to save output: {e}")
            return False
    
    def process(self, input_dir: Path, output_dir: Path, preprocess: bool = True) -> Dict[str, Any]:
        """
        Main processing pipeline: find image, extract text, save output.
        
        Args:
            input_dir: Directory to search for input images
            output_dir: Directory to save output JSON
            preprocess: Apply image preprocessing
            
        Returns:
            Dictionary with processing results
        """
        self.logger.info("="*70)
        self.logger.info("[START] Starting OCR Processing")
        self.logger.info("="*70)
        
        # Find image
        image_path = self.find_image(input_dir)
        
        if not image_path:
            output = self.create_output_json(
                success=False,
                error="No image file starting with 'img' found in input directory"
            )
            return output
        
        # Extract text
        success, text, error = self.extract_text(image_path, preprocess)
        
        # Create output
        output = self.create_output_json(
            success=success,
            filename=image_path.name,
            extracted_text=text,
            error=error
        )
        
        # Save to file
        output_path = output_dir / "extracted_text.json"
        self.save_output(output, output_path)
        
        self.logger.info("="*70)
        self.logger.info("[COMPLETE] Processing Complete")
        self.logger.info("="*70)
        
        return output


def main():
    """Main entry point with command-line interface."""
    parser = argparse.ArgumentParser(
        description='Extract text from images using OCR',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ocr.py                          # Use default paths
  python ocr.py -v                       # Verbose output
  python ocr.py --no-preprocess          # Skip image preprocessing
  python ocr.py --lang eng+hin           # Use multiple languages
  python ocr.py --input custom/path      # Custom input directory
        """
    )
    
    parser.add_argument(
        '--input',
        type=str,
        help='Input directory path (default: ../frontend_input/)',
        default=None
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Output directory path (default: ../frontend_output/)',
        default=None
    )
    
    parser.add_argument(
        '--lang',
        type=str,
        default='eng',
        help='Tesseract language code (default: eng). Use + for multiple: eng+hin'
    )
    
    parser.add_argument(
        '--no-preprocess',
        action='store_true',
        help='Skip image preprocessing'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--no-summary',
        action='store_true',
        help='Skip automatic summary generation'
    )
    
    args = parser.parse_args()
    
    # Determine paths
    script_dir = Path(__file__).parent
    
    if args.input:
        input_dir = Path(args.input)
    else:
        input_dir = script_dir.parent / "frontend_input"
    
    if args.output:
        output_dir = Path(args.output)
    else:
        output_dir = script_dir.parent / "frontend_output"
    
    # Initialize processor
    processor = OCRProcessor(tesseract_lang=args.lang, verbose=args.verbose)
    
    # Process
    result = processor.process(input_dir, output_dir, preprocess=not args.no_preprocess)
    
    # Print result to console
    print("\n" + "="*70)
    print("OCR RESULTS")
    print("="*70)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("="*70 + "\n")
    
    # Automatically generate summary if OCR was successful
    if result['success'] and not args.no_summary:
        print("="*70)
        print("Automatically generating summary...")
        print("="*70 + "\n")
        
        try:
            import subprocess
            
            # Path to ocr_summary.py
            summary_script = script_dir.parent / "ocr_summary" / "ocr_summary.py"
            
            if summary_script.exists():
                # Get Python executable path
                python_exe = sys.executable
                
                # Run ocr_summary.py
                summary_args = [python_exe, str(summary_script)]
                if args.verbose:
                    summary_args.append('-v')
                
                result_summary = subprocess.run(
                    summary_args,
                    capture_output=False,
                    text=True
                )
                
                if result_summary.returncode == 0:
                    print("\n[SUCCESS] Summary generation completed successfully!")
                else:
                    print("\n[WARNING]  Summary generation completed with warnings")
            else:
                print(f"[WARNING]  Summary script not found at: {summary_script}")
                print("   Skipping summary generation")
        
        except Exception as e:
            print(f"[WARNING]  Could not generate summary: {e}")
            print("   OCR extraction was successful, but summary generation failed")
    
    # Exit with appropriate code
    sys.exit(0 if result['success'] else 1)


if __name__ == "__main__":
    main()
