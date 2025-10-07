# Rediit: Reddit News Summarizer

Given a user-submitted news item (text, URL, or image), find the most relevant Reddit discussions and present a concise, ranked summary.

## Features
- Text or URL input (URL is scraped + cleaned via readability + bs4)
- Image input via OCR (pytesseract + Pillow) — optional if Tesseract is installed
- Reddit discovery using public JSON endpoints (no API key)
- BM25-based ranking across post text and top comments
- Concise bullet summaries using simple sentence scoring

## API
- `POST /analyze`
  - JSON body:
    ```json
    { "input_type": "text"|"url", "headline": "...", "body": "...", "url": "...", "query": "...", "search_limit": 10, "top_k": 5 }
    ```
- `POST /analyze-image`
  - Multipart form with `file` image.

## Local Setup
1. Python 3.10+
2. Create venv and install deps:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r backend/rediit/requirements.txt
   ```
3. (Optional, for OCR) Install Tesseract OCR on macOS:
   ```bash
   brew install tesseract
   ```
4. Run server:
   ```bash
   uvicorn backend.rediit.app.main:app --reload
   ```

Open http://127.0.0.1:8000/docs for interactive docs.

## Notes
- Reddit public endpoints are rate-limited. We set a custom User-Agent; heavy usage may require backoff/caching.
- Summarization is lightweight and extractive to keep dependencies small.
