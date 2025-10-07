"""
News API integration using Reddit as the news source.
This bridges the news article interface with Reddit discussions.
"""
from typing import List
from dataclasses import dataclass
from .reddit import search_reddit, fetch_thread_details
from .ranking import rank_threads


@dataclass
class NewsArticle:
    """News article data structure matching NewsAPI format."""
    title: str
    description: str
    url: str
    source: str
    published_at: str = None
    author: str = None
    url_to_image: str = None


def search_news(query: str, limit: int = 10) -> List[NewsArticle]:
    """
    Search for news articles using Reddit as the source.
    Maps Reddit threads to news article format.
    
    Args:
        query: Search query string
        limit: Maximum number of results to return
        
    Returns:
        List of NewsArticle objects
    """
    # Search Reddit threads
    threads = search_reddit(query=query, limit=limit)
    
    # Fetch thread details with comments
    detailed_threads = [fetch_thread_details(t) for t in threads]
    
    # Rank threads using BM25
    ranked_threads = rank_threads(query=query, threads=detailed_threads)
    
    # Convert threads to news article format
    articles = []
    for thread in ranked_threads:
        thread_url = thread.url or ("https://www.reddit.com" + thread.permalink)
        description = thread.selftext[:300] if thread.selftext else f"Discussion with {thread.num_comments} comments"
        
        articles.append(NewsArticle(
            title=thread.title,
            description=description,
            url=thread_url,
            source=f"r/{thread.subreddit}",
            published_at=None,
            author=None,
            url_to_image=None,
        ))
    
    return articles
