# 📸 OCR Text Extraction System

Advanced OCR system that automatically detects and extracts text from images using Tesseract OCR.

## ✨ Features

- 🔍 **Auto-detection**: Automatically finds images starting with "img" in input directory
- 📝 **Multiple formats**: Supports JPG, PNG, BMP, TIFF, WEBP
- 🎨 **Image preprocessing**: Enhances images for better OCR accuracy
- 📊 **JSON output**: Structured output with metadata
- 🛡️ **Robust error handling**: Comprehensive error messages
- 🌐 **Multi-language support**: Configure Tesseract language
- 📋 **Command-line interface**: Flexible CLI with multiple options

## 🔧 Installation

### 1. Install Tesseract OCR

**Windows:**
```powershell
# Download and install from: https://github.com/UB-Mannheim/tesseract/wiki
# Or use chocolatey:
choco install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

### 2. Install Python Dependencies

```bash
cd OCR
pip install -r requirements.txt
```

## 📁 Directory Structure

```
Backend/
├── OCR/
│   ├── ocr.py              # Main OCR script
│   ├── requirements.txt     # Python dependencies
│   └── README.md           # This file
├── frontend_input/          # Place images here (auto-created)
│   └── img*.{jpg,png,...}  # Images to process
└── frontend_output/         # JSON output saved here (auto-created)
    └── extracted_text.json  # Extraction results
```

## 🚀 Usage

### Basic Usage

```bash
python ocr.py
```

This will:
1. Search for image starting with "img" in `../frontend_input/`
2. Extract text using OCR
3. Save result to `../frontend_output/extracted_text.json`
4. Print result to console

### Advanced Options

```bash
# Verbose output
python ocr.py -v

# Skip image preprocessing
python ocr.py --no-preprocess

# Use Hindi + English
python ocr.py --lang eng+hin

# Custom input/output directories
python ocr.py --input /path/to/images --output /path/to/output

# All options combined
python ocr.py -v --lang eng --input custom/path --output custom/output
```

## 📊 Output Format

```json
{
  "success": true,
  "filename": "img_example.jpg",
  "extracted_text": "Full extracted text content here...",
  "timestamp": "2025-10-06T12:34:56.789012",
  "character_count": 245,
  "line_count": 12,
  "error": null
}
```

### Output Fields

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether extraction succeeded |
| `filename` | string | Name of processed image file |
| `extracted_text` | string | Full extracted text content |
| `timestamp` | string | ISO format timestamp |
| `character_count` | integer | Number of characters extracted |
| `line_count` | integer | Number of lines in text |
| `error` | string/null | Error message if failed |

## 🎯 Supported Image Formats

- ✅ JPEG/JPG (`.jpg`, `.jpeg`)
- ✅ PNG (`.png`)
- ✅ BMP (`.bmp`)
- ✅ TIFF (`.tiff`, `.tif`)
- ✅ WebP (`.webp`)

**Note**: Filename must start with "img" (case-insensitive)

Examples: `img_001.jpg`, `IMG_Photo.png`, `image_scan.tiff`

## 🔍 Image Preprocessing

The script automatically applies these enhancements:

1. **Grayscale conversion**: Improves text detection
2. **Contrast enhancement**: Makes text more readable
3. **Sharpening**: Enhances edge definition
4. **Upscaling**: Resizes small images for better accuracy

To disable preprocessing:
```bash
python ocr.py --no-preprocess
```

## 🌐 Multi-Language Support

### Available Languages

To use multiple languages, use `+` separator:

```bash
# English + Hindi
python ocr.py --lang eng+hin

# English + Spanish
python ocr.py --lang eng+spa

# English + French + German
python ocr.py --lang eng+fra+deu
```

### Common Language Codes

| Language | Code |
|----------|------|
| English | `eng` |
| Hindi | `hin` |
| Spanish | `spa` |
| French | `fra` |
| German | `deu` |
| Chinese (Simplified) | `chi_sim` |
| Arabic | `ara` |

## 🛠️ Troubleshooting

### "Tesseract not found" Error

**Solution**: Install Tesseract and add to PATH

**Windows**:
```powershell
# Add to PATH or set in script:
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### "No image found" Error

**Solution**: 
- Ensure image filename starts with "img"
- Check image is in `../frontend_input/` directory
- Verify image format is supported

### Poor OCR Accuracy

**Tips**:
- Use high-resolution images (minimum 300 DPI)
- Ensure good contrast between text and background
- Use clear, non-decorative fonts
- Try preprocessing: `python ocr.py` (enabled by default)
- Avoid skewed or rotated text

### Permission Errors

**Solution**: 
- Check file permissions
- Run with appropriate user privileges
- Ensure directories are writable

## 📝 Examples

### Example 1: Basic Text Extraction

```bash
# Place img_document.jpg in ../frontend_input/
python ocr.py
```

**Output**: `../frontend_output/extracted_text.json`

### Example 2: Verbose Processing

```bash
python ocr.py -v
```

**Output**: Detailed logs showing each processing step

### Example 3: Multi-language Document

```bash
# For document with English and Hindi text
python ocr.py --lang eng+hin -v
```

## 🔧 Configuration

### Custom Tesseract Path (if needed)

Edit `ocr.py` and add after imports:

```python
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Your\Custom\Path\tesseract.exe'
```

### Custom OCR Settings

Modify the `custom_config` in `extract_text()` method:

```python
# Current (default)
custom_config = r'--oem 3 --psm 6'

# For single column text
custom_config = r'--oem 3 --psm 4'

# For sparse text
custom_config = r'--oem 3 --psm 11'
```

## 🎓 PSM Modes Explained

| PSM | Description |
|-----|-------------|
| 0 | Orientation and script detection only |
| 3 | Fully automatic page segmentation (default) |
| 4 | Single column of text |
| 6 | Uniform block of text (used by default) |
| 7 | Single text line |
| 11 | Sparse text |

## 🚀 Integration Example

```python
from pathlib import Path
from ocr import OCRProcessor

# Initialize
processor = OCRProcessor(tesseract_lang='eng', verbose=True)

# Process
input_dir = Path("../frontend_input")
output_dir = Path("../frontend_output")
result = processor.process(input_dir, output_dir)

# Use result
if result['success']:
    print(f"Extracted: {result['extracted_text']}")
else:
    print(f"Error: {result['error']}")
```

## 📦 Dependencies

- **pytesseract** (>=0.3.10): Python wrapper for Tesseract
- **Pillow** (>=10.0.0): Image processing library
- **Python 3.8+**: Required Python version

## 📄 License

This OCR system is part of the Mock Hackathon Backend project.

## 🤝 Contributing

For improvements or bug reports, please contact the development team.

---

**Last Updated**: October 6, 2025
