# API Configuration Guide

## Why URLs and Articles Aren't Showing

Your backend needs API keys to fetch related news articles and external verification. Currently:

- ✅ **Heuristic Analysis**: Working (analyzes text patterns)
- ⚠️ **ML Analysis**: Model file missing (optional - needs training)
- ❌ **NewsAPI**: Needs API key to fetch related articles
- ❌ **Reddit Analysis**: Needs API credentials for sentiment
- ❌ **Google Fact Check**: Needs API key for fact verification

## How to Add API Keys

### 1. Create a `.env` file in your project root:

```env
# Google Fact Check API
GOOGLE_FACT_CHECK_API_KEY=your_key_here

# News API (FREE - for fetching related news articles)
NEWS_API_KEY=your_key_here

# Reddit API (for social media sentiment)
REDDIT_CLIENT_ID=your_id_here
REDDIT_CLIENT_SECRET=your_secret_here
```

### 2. Get API Keys (All FREE):

#### **NewsAPI** (Most Important for Articles):
1. Visit: https://newsapi.org/register
2. Sign up for free account
3. Get your API key
4. Add to `.env` as `NEWS_API_KEY`

#### **Google Fact Check API**:
1. Visit: https://console.cloud.google.com/
2. Create a new project
3. Enable "Fact Check Tools API"
4. Create credentials (API Key)
5. Add to `.env` as `GOOGLE_FACT_CHECK_API_KEY`

#### **Reddit API**:
1. Visit: https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Select "script" type
4. Get client ID and secret
5. Add to `.env`

### 3. Restart Backend

After adding API keys:
```powershell
# Stop current backend
Get-Process python | Stop-Process -Force

# Restart
cd "C:\Users\Pratham Shah\OneDrive\Desktop\sem 3\bc"
.venv\Scripts\python.exe app.py
```

## What You'll Get With API Keys

### With NewsAPI:
- ✅ Related news articles
- ✅ Source verification
- ✅ Cross-referencing with major news outlets
- ✅ Article titles, URLs, and sources

### With Reddit API:
- ✅ Social media sentiment
- ✅ Community discussions
- ✅ Upvote/downvote ratios
- ✅ Controversy indicators

### With Google Fact Check:
- ✅ Previously fact-checked claims
- ✅ Verified ratings (true/false)
- ✅ Fact-checking organization sources
- ✅ Published fact-check articles

## Current Status Without API Keys

Your system still works with:
- ✅ **Heuristic Analysis** (pattern detection)
- ✅ **Text Analysis** (linguistic features)
- ✅ **Confidence Scoring**
- ✅ **Verdict Generation**

## Quick Test With NewsAPI

Once you add `NEWS_API_KEY`, you'll see output like:

```json
{
  "newsapi_analysis": {
    "articles_found": 15,
    "articles": [
      {
        "title": "Scientists Discover Earth-like Planet",
        "source": "BBC News",
        "url": "https://bbc.com/news/...",
        "publishedAt": "2025-01-15"
      },
      ...
    ]
  }
}
```

## Priority Recommendation

**Start with NewsAPI** - It's:
- ✅ Completely FREE
- ✅ Easy to set up (2 minutes)
- ✅ Provides the most visible results (articles & URLs)
- ✅ No credit card required

Get it here: https://newsapi.org/register

