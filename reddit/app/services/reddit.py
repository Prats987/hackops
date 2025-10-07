from typing import Dict, List
import requests

from ..schemas import ThreadLite, ThreadDetails, Comment

BASE = "https://www.reddit.com"
UA = {"User-Agent": "RediitBot/0.1 (+https://example.com)"}


def search_reddit(query: str, limit: int = 10) -> List[ThreadLite]:
    url = f"{BASE}/search.json"
    params = {"q": query, "sort": "relevance", "limit": str(limit)}
    r = requests.get(url, params=params, headers=UA, timeout=20)
    r.raise_for_status()
    data = r.json()

    items: List[ThreadLite] = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        items.append(
            ThreadLite(
                id=d.get("id"),
                title=d.get("title") or "",
                subreddit=d.get("subreddit") or "",
                score=int(d.get("score") or 0),
                num_comments=int(d.get("num_comments") or 0),
                permalink=d.get("permalink") or "",
                selftext=d.get("selftext") or "",
                url=f"{BASE}{d.get('permalink')}" if d.get("permalink") else (d.get("url_overridden_by_dest") or d.get("url") or ""),
            )
        )
    return items


def fetch_thread_details(thread: ThreadLite) -> ThreadDetails:
    # Fetch comments JSON
    comments_url = f"{BASE}/comments/{thread.id}.json"
    r = requests.get(comments_url, headers=UA, timeout=20)
    if r.status_code != 200:
        return ThreadDetails(**thread.dict(), comments=[])
    try:
        arr = r.json()
        # arr[1] usually contains comments
        comments_raw = arr[1].get("data", {}).get("children", []) if isinstance(arr, list) and len(arr) > 1 else []
        comments: List[Comment] = []
        for c in comments_raw:
            kind = c.get("kind")
            d = c.get("data", {})
            if kind == "t1":  # comment
                body = d.get("body") or ""
                if body:
                    comments.append(Comment(id=d.get("id"), body=body, score=int(d.get("score") or 0)))
        # Sort comments by score desc, take top 50
        comments.sort(key=lambda x: x.score, reverse=True)
        comments = comments[:50]
        return ThreadDetails(**thread.dict(), comments=comments)
    except Exception:
        return ThreadDetails(**thread.dict(), comments=[])
