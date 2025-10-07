import re
from typing import List
from rapidfuzz import fuzz

from ..schemas import ThreadDetails, SummaryItem


_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _sentences(text: str) -> List[str]:
    if not text:
        return []
    # Basic split; keep it simple to avoid heavy deps
    sents = re.split(r"(?<=[.!?])\s+", text)
    # Clean
    out = []
    for s in sents:
        s = s.strip()
        if len(s) > 20:
            out.append(s)
    return out


def _top_sentences(query: str, corpus: str, k: int = 5) -> List[str]:
    sents = _sentences(corpus)
    if not sents:
        return []
    scored = [(s, fuzz.token_set_ratio(query, s)) for s in sents]
    scored.sort(key=lambda x: x[1], reverse=True)
    # Deduplicate roughly
    seen = set()
    res = []
    for s, _ in scored:
        key = s[:100]
        if key in seen:
            continue
        seen.add(key)
        res.append("• " + s)
        if len(res) >= k:
            break
    return res


def summarize_thread(query: str, thread: ThreadDetails) -> SummaryItem:
    # Build corpus from selftext + top comments
    comments_text = " \n".join([c.body for c in thread.comments[:20]])
    corpus = (thread.selftext or "") + "\n" + comments_text
    key_points = _top_sentences(query, corpus, k=5)

    url = thread.url or ("https://www.reddit.com" + thread.permalink)

    # Rank is assigned by caller after sorting; we set -1 here, and caller will overwrite
    item = SummaryItem(
        rank=-1,
        title=thread.title,
        subreddit=thread.subreddit,
        score=thread.score,
        num_comments=thread.num_comments,
        url=url,
        key_points=key_points or ["• Discussion found but no concise comments extracted."],
    )
    return item
