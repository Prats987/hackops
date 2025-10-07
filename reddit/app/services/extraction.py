import io
import re
from dataclasses import dataclass
from typing import Optional

import requests
from bs4 import BeautifulSoup
from readability import Document

try:
    from PIL import Image
    import pytesseract  # requires Tesseract installed on system
except Exception:  # pragma: no cover
    Image = None
    pytesseract = None


@dataclass
class ScrapeResult:
    title: Optional[str]
    text: Optional[str]


@dataclass
class OCRSimpleResult:
    title: Optional[str]
    text: Optional[str]
    error: Optional[str] = None


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text


def scrape_url(url: str) -> ScrapeResult:
    try:
        headers = {"User-Agent": "RediitBot/0.1 (+https://example.com)"}
        resp = requests.get(url, timeout=15, headers=headers)
        resp.raise_for_status()
    except Exception:
        return ScrapeResult(title=None, text=None)

    # Try readability to get main content
    try:
        doc = Document(resp.text)
        title = clean_text(doc.short_title())
        html = doc.summary(html_partial=True)
        soup = BeautifulSoup(html, "html.parser")
        text = clean_text(soup.get_text(" "))
        if text:
            return ScrapeResult(title=title, text=text)
    except Exception:
        pass

    # Fallback: basic <p> extraction
    try:
        soup = BeautifulSoup(resp.text, "html.parser")
        title = clean_text(soup.title.get_text()) if soup.title else None
        paragraphs = [clean_text(p.get_text(" ")) for p in soup.find_all("p")]
        text = clean_text(" ".join([p for p in paragraphs if p]))
        return ScrapeResult(title=title, text=text or None)
    except Exception:
        return ScrapeResult(title=None, text=None)


def ocr_image(data: bytes) -> OCRSimpleResult:
    if pytesseract is None or Image is None:
        return OCRSimpleResult(title=None, text=None, error="pytesseract/Pillow not available or system Tesseract not installed")
    try:
        img = Image.open(io.BytesIO(data))
        txt = pytesseract.image_to_string(img)
        txt = clean_text(txt)
        # Heuristic: first line as title if looks headline-ish
        first_line = (txt.split("\n")[0] or "").strip() if txt else None
        return OCRSimpleResult(title=first_line if first_line else None, text=txt)
    except Exception as e:
        return OCRSimpleResult(title=None, text=None, error=str(e))
