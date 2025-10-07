from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

from .schemas import AnalyzeRequest, AnalyzeResponse, AnalyzeImageResponse, NewsArticleItem
from .services.extraction import scrape_url, ocr_image
from .services.newsapi import search_news

app = FastAPI(title="Rediit: Reddit News Summarizer", version="0.1.0")

# CORS (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    # 1) Normalize input to text_to_analyze
    if request.input_type == "text":
        if not request.headline and not request.body:
            raise HTTPException(status_code=400, detail="Provide 'headline' or 'body' for text input_type")
        text_to_analyze = ((request.headline or "") + "\n" + (request.body or "")).strip()
        headline = request.headline or (request.body[:120] if request.body else "")
    elif request.input_type == "url":
        if not request.url:
            raise HTTPException(status_code=400, detail="Provide 'url' for url input_type")
        scraped = scrape_url(request.url)
        if not scraped.text:
            raise HTTPException(status_code=422, detail="Could not extract text from URL")
        text_to_analyze = scraped.text
        headline = scraped.title or request.url
    else:
        raise HTTPException(status_code=400, detail="input_type must be 'text' or 'url'")

    query = (request.query or headline or text_to_analyze[:160]).strip()

    # 2) Search news articles using NewsAPI
    top_k = request.top_k or 5
    news_articles = search_news(query=query, limit=request.search_limit or 10)

    # 3) Return top K articles
    articles = []
    for idx, article in enumerate(news_articles[:top_k], start=1):
        articles.append(NewsArticleItem(
            rank=idx,
            title=article.title,
            description=article.description,
            url=article.url,
            source=article.source,
            published_at=article.published_at,
            author=article.author,
            image_url=article.url_to_image,
        ))

    return AnalyzeResponse(
        query=query,
        source_headline=headline,
        articles=articles,
    )


@app.post("/analyze-image", response_model=AnalyzeImageResponse)
async def analyze_image(file: UploadFile = File(...), search_limit: Optional[int] = 8, top_k: Optional[int] = 5):
    # 1) OCR
    ocr = ocr_image(await file.read())
    if not ocr.text:
        raise HTTPException(status_code=422, detail=f"OCR failed: {ocr.error or 'no text found'}")

    query = ocr.title or (ocr.text[:160])

    # 2) Search news articles
    news_articles = search_news(query=query, limit=search_limit or 8)

    # 3) Return top K articles
    articles = []
    for idx, article in enumerate(news_articles[: (top_k or 5)], start=1):
        articles.append(NewsArticleItem(
            rank=idx,
            title=article.title,
            description=article.description,
            url=article.url,
            source=article.source,
            published_at=article.published_at,
            author=article.author,
            image_url=article.url_to_image,
        ))

    return AnalyzeImageResponse(query=query, ocr_text=ocr.text, articles=articles)
