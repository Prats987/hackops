from typing import List, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    input_type: str  # 'text' | 'url'
    headline: Optional[str] = None
    body: Optional[str] = None
    url: Optional[str] = None
    query: Optional[str] = None
    search_limit: Optional[int] = 10
    top_k: Optional[int] = 5


class ThreadLite(BaseModel):
    id: str
    title: str
    subreddit: str
    score: int
    num_comments: int
    permalink: str
    selftext: Optional[str] = None
    url: Optional[str] = None


class Comment(BaseModel):
    id: str
    body: str
    score: int


class ThreadDetails(ThreadLite):
    comments: List[Comment] = Field(default_factory=list)


class NewsArticleItem(BaseModel):
    rank: int
    title: str
    description: Optional[str] = None
    url: str
    source: str
    published_at: Optional[str] = None
    author: Optional[str] = None
    image_url: Optional[str] = None


class AnalyzeResponse(BaseModel):
    query: str
    source_headline: Optional[str] = None
    articles: List[NewsArticleItem]


class OCRResult(BaseModel):
    title: Optional[str]
    text: Optional[str]
    error: Optional[str]


class AnalyzeImageResponse(BaseModel):
    query: str
    ocr_text: str
    articles: List[NewsArticleItem]
