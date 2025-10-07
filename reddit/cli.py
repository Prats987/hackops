#!/usr/bin/env python3
"""
CLI version of Rediit - Reddit News Summarizer
Run directly from terminal without FastAPI server
"""
import sys
from app.services.extraction import scrape_url
from app.services.reddit import search_reddit, fetch_thread_details
from app.services.ranking import rank_threads


def main():
    print("=" * 60)
    print("REDIIT - Reddit News Summarizer (CLI)")
    print("=" * 60)
    print()
    
    # Get input type
    print("Select input type:")
    print("1. Text (headline/body)")
    print("2. URL")
    choice = input("Enter choice (1 or 2): ").strip()
    
    query = None
    headline = None
    
    if choice == "1":
        print("\n--- Text Input ---")
        headline = input("Enter headline: ").strip()
        body = input("Enter body (optional): ").strip()
        query = headline if headline else body
        
    elif choice == "2":
        print("\n--- URL Input ---")
        url = input("Enter URL: ").strip()
        print(f"\nScraping {url}...")
        scraped = scrape_url(url)
        if not scraped.text:
            print("❌ Could not extract text from URL")
            sys.exit(1)
        query = scraped.title or scraped.text[:160]
        headline = scraped.title or url
        print(f"✓ Extracted: {headline}")
    else:
        print("Invalid choice")
        sys.exit(1)
    
    if not query:
        print("❌ No query text found")
        sys.exit(1)
    
    # Get search parameters
    print()
    search_limit = input("Number of threads to search (default 10): ").strip()
    search_limit = int(search_limit) if search_limit else 10
    
    top_k = input("Number of top results to show (default 5): ").strip()
    top_k = int(top_k) if top_k else 5
    
    print()
    print(f"🔍 Searching Reddit for: {query}")
    print()
    
    # Search Reddit
    threads = search_reddit(query=query, limit=search_limit)
    print(f"✓ Found {len(threads)} threads")
    
    # Fetch details
    print("📥 Fetching thread details and comments...")
    detailed_threads = [fetch_thread_details(t) for t in threads]
    
    # Rank
    print("📊 Ranking by relevance...")
    ranked = rank_threads(query=query, threads=detailed_threads)
    
    # Display results
    print()
    print("=" * 60)
    print(f"TOP {top_k} REDDIT DISCUSSIONS")
    print("=" * 60)
    print()
    
    for idx, thread in enumerate(ranked[:top_k], start=1):
        url = thread.url or ("https://www.reddit.com" + thread.permalink)
        print(f"#{idx} - {thread.title}")
        print(f"   Subreddit: r/{thread.subreddit}")
        print(f"   Score: {thread.score} | Comments: {thread.num_comments}")
        print(f"   URL: {url}")
        print()
    
    print("=" * 60)
    print("✓ Done!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
