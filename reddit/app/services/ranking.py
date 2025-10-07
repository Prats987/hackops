import re
from typing import List

from rank_bm25 import BM25Okapi

from ..schemas import ThreadDetails


def _tokenize(text: str) -> List[str]:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return [t for t in text.split() if t]


def _thread_doc(thread: ThreadDetails) -> str:
    comments_text = " \n".join([c.body for c in thread.comments[:30]])
    return f"{thread.title}\n{thread.selftext or ''}\n{comments_text}"


def rank_threads(query: str, threads: List[ThreadDetails]) -> List[ThreadDetails]:
    if not threads:
        return []
    docs = [_thread_doc(t) for t in threads]
    tokenized_corpus = [_tokenize(d) for d in docs]
    bm25 = BM25Okapi(tokenized_corpus)
    scores = bm25.get_scores(_tokenize(query))
    scored = list(zip(threads, scores))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [t for t, _ in scored]
