# 📝 OCR Summary Generator

Automatically generates concise 5-7 line summaries from OCR extracted text using Gemini AI.

## ✨ Features

- 🤖 **AI-Powered**: Uses Gemini 2.0 Flash for intelligent summarization
- 📊 **Structured Output**: JSON format with metadata
- 🎯 **Precise Length**: Generates exactly 5-7 line summaries
- 🔄 **Auto-Detection**: Automatically reads from OCR output
- 📝 **Professional**: Clear, concise, and informative summaries
- 💾 **Dual Output**: Saves JSON and displays in console

## 🔧 Installation

### Install Dependencies

```bash
cd ocr_summary
pip install -r requirements.txt
```

**Requirements:**
- `google-generativeai>=0.3.0`
- `python-dotenv>=1.0.0`

### Configure API Key

Create a `.env` file with your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

## 📁 Directory Structure

```
Backend/
├── ocr_summary/
│   ├── ocr_summary.py      # Main script
│   ├── requirements.txt     # Dependencies
│   ├── .env                # API keys
│   └── README.md           # This file
├── frontend_output/         # Input/Output directory
│   ├── extracted_text.json  # OCR output (input)
│   └── summary.json        # Summary (output)
```

## 🚀 Usage

### Basic Usage

```bash
python ocr_summary.py
```

This will:
1. Read OCR output from `../frontend_output/extracted_text.json`
2. Generate a 5-7 line summary using Gemini AI
3. Save result to `../frontend_output/summary.json`
4. Display summary in console

### Verbose Mode

```bash
python ocr_summary.py -v
```

Shows detailed processing steps and metadata.

### Custom Paths

```bash
# Custom input file
python ocr_summary.py --input path/to/ocr_output.json

# Custom output file
python ocr_summary.py --output path/to/summary.json

# Both custom
python ocr_summary.py --input custom_input.json --output custom_output.json
```

## 📊 Output Format

### Console Output

```
======================================================================
📋 SUMMARY
======================================================================

[5-7 line summary here]

======================================================================
✅ Original text: 2345 characters, 51 lines
✅ Summary: 7 lines
✅ Saved to: ../frontend_output/summary.json
======================================================================
```

### JSON Output (`summary.json`)

```json
{
  "success": true,
  "original_file": "img_resume.png",
  "ocr_timestamp": "2025-10-06T00:58:31.473041",
  "summary_timestamp": "2025-10-06T01:05:30.123456",
  "original_character_count": 2345,
  "original_line_count": 51,
  "summary": "Full 5-7 line summary text here...",
  "summary_line_count": 7,
  "extracted_text": "Original OCR extracted text..."
}
```

### Output Fields

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether summarization succeeded |
| `original_file` | string | Name of original image file |
| `ocr_timestamp` | string | When OCR was performed |
| `summary_timestamp` | string | When summary was generated |
| `original_character_count` | integer | Character count in original text |
| `original_line_count` | integer | Line count in original text |
| `summary` | string | Generated 5-7 line summary |
| `summary_line_count` | integer | Number of lines in summary |
| `extracted_text` | string | Full original OCR text |

## 🔄 Typical Workflow

```bash
# Step 1: Extract text from image
cd ../OCR
python ocr.py

# Step 2: Generate summary
cd ../ocr_summary
python ocr_summary.py -v
```

## 🎯 Summary Quality

The Gemini AI model is instructed to:
- ✅ Generate **exactly 5-7 lines**
- ✅ Focus on **most important information**
- ✅ Maintain **key details** (names, dates, numbers)
- ✅ Use **clear, professional language**
- ✅ Each line is a **complete thought**
- ✅ No added information (only from original text)

## 📝 Example

### Input (OCR Extracted Text)
```
SHARVI SHAH
Senior mechanical engineering student...
[2345 characters, 51 lines]
```

### Output (Summary)
```
Sharvi Shah is a senior mechanical engineering student graduating in May 2028 
with a B.Tech. in Artificial Intelligence and Data Science (9.45 GPA).
She possesses experience in medical device manufacturing, product development, 
and applications of software and hardware.
Shah seeks a full-time position in FDA-regulated industries such as medical 
device manufacturing and pharmaceutical production.
Her technical skills include data analysis tools (JMP, Minitab), design 
software (SOLIDWORKS, LabVIEW, MATLAB), and programming languages (Python, 
C++, SQL).
Notable projects include a stock price prediction model using LSTM and a 
sensor for quadriplegic patients.
She has also contributed to open-source projects and is involved in DJS 
Robocon and NSDC.
Sharvi is a National Instruments Certified LabVIEW Associate Developer 
(August 2019).
```

**Result**: 7 lines, 95% compression from 2345 characters

## 🛠️ Integration

### Use as Module

```python
from pathlib import Path
from ocr_summary import OCRSummarizer

# Initialize
summarizer = OCRSummarizer(
    gemini_api_key="your_api_key",
    verbose=True
)

# Process
result = summarizer.process(
    ocr_output_path=Path("../frontend_output/extracted_text.json"),
    summary_output_path=Path("../frontend_output/summary.json")
)

# Use result
if result['success']:
    print(f"Summary: {result['summary']}")
    print(f"Lines: {result['summary_line_count']}")
```

### Custom Summary Length

To modify the summary length, edit the prompt in `generate_summary()` method:

```python
# Change from "5-7 lines" to your desired length
prompt = f"""...provide a summary in EXACTLY 3-5 lines..."""
```

## 🔍 Error Handling

The script handles:
- ❌ Missing OCR output file
- ❌ Invalid JSON format
- ❌ Empty extracted text
- ❌ Failed OCR extraction
- ❌ Gemini API errors
- ❌ Missing API keys

All errors are reported with clear messages.

## 🎓 Use Cases

- **Resume Summarization**: Extract key qualifications
- **Document Analysis**: Quick overview of long documents
- **Content Review**: Fast understanding of extracted text
- **Data Processing**: Automated document summary pipeline
- **Information Extraction**: Key details from forms/receipts

## 📦 Dependencies

- **google-generativeai**: Gemini AI SDK
- **python-dotenv**: Environment variable management
- **Python 3.8+**: Required Python version

## 🔐 API Key Setup

### Get Gemini API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Create a new API key
3. Add to `.env` file:
   ```
   GEMINI_API_KEY=your_key_here
   ```

## 🚨 Troubleshooting

### "GEMINI_API_KEY not found"
**Solution**: Create `.env` file with your Gemini API key

### "OCR output file not found"
**Solution**: Run OCR extraction first (`python ../OCR/ocr.py`)

### "No text was extracted"
**Solution**: Check OCR output, ensure image contains text

### API Rate Limits
**Solution**: Wait or upgrade Gemini API quota

## 🎉 Complete Pipeline

```bash
# 1. Extract text from image
cd OCR
python ocr.py

# 2. Generate summary
cd ../ocr_summary
python ocr_summary.py -v

# Results available in:
# - ../frontend_output/extracted_text.json (full OCR)
# - ../frontend_output/summary.json (summary)
```

## 📄 License

Part of the Mock Hackathon Backend project.

---

**Last Updated**: October 6, 2025  
**Status**: Production Ready
