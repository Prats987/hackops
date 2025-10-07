# ⚡ Quick Start - 5 Minutes Setup

## Prerequisites Checklist
- [ ] Python 3.8+ installed
- [ ] Google Fact Check API key ([Get it here](https://console.cloud.google.com/))
- [ ] Tesseract OCR installed ([Windows](https://github.com/UB-Mannheim/tesseract/wiki))

## Setup in 5 Steps

### 1. Install Dependencies (1 min)
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure API Key (30 sec)
```bash
# Copy example file
copy .env.example .env

# Edit .env and add your Google API key:
# GOOGLE_FACT_CHECK_API_KEY=your_key_here
```

### 3. Run the Server (10 sec)
```bash
python app.py
```

Server starts at: `http://localhost:5000`

### 4. Test It Works (30 sec)
```bash
# In a new terminal
python test_api.py
```

### 5. Try Your First API Call (1 min)
```bash
curl -X POST http://localhost:5000/api/analyze -H "Content-Type: application/json" -d "{\"text\": \"Breaking news: miracle cure discovered!\"}"
```

## 🎯 Main Features

### 1. Evidence Integration (Google Fact Check API)
```python
# Get fact-checked evidence for any claim
POST /api/fact-check
{
  "query": "COVID-19 vaccines contain microchips"
}
```

**Returns:**
- Supporting articles
- Contradicting articles  
- Mixed/unverified articles
- Source credibility ratings

### 2. Text Analysis
```python
POST /api/analyze
{
  "text": "Your news article here..."
}
```

**Returns:**
- Verdict (LIKELY_FAKE, QUESTIONABLE, NEEDS_VERIFICATION, LIKELY_RELIABLE)
- Confidence score (0-1)
- Detailed reasoning
- Evidence from Google Fact Check

### 3. URL Extraction
```python
POST /api/analyze
{
  "url": "https://example.com/article"
}
```

### 4. Image OCR
```python
POST /api/analyze
{
  "image": "data:image/png;base64,..."
}
```

## 📊 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check API status |
| `/api/analyze` | POST | Analyze news (text/URL/image) |
| `/api/fact-check` | POST | Get Google Fact Check results |
| `/api/evidence/search` | POST | Search supporting/contradicting evidence |

## 🔧 Troubleshooting

**"API key not configured"**
→ Check your `.env` file has `GOOGLE_FACT_CHECK_API_KEY`

**"Tesseract not found"**  
→ Install Tesseract OCR and update path in `services/text_extractor.py`

**"Port in use"**
→ Change `PORT=5001` in `.env`

## 📚 Documentation

- **Detailed Setup**: See `SETUP_GUIDE.md`
- **API Examples**: See `API_EXAMPLES.md`
- **Full Documentation**: See `README.md`
- **Postman Collection**: Import `postman_collection.json`

## 🚀 Next Steps

1. **Test with Postman**: Import `postman_collection.json`
2. **Read API Examples**: Check `API_EXAMPLES.md` for all use cases
3. **Integrate with Frontend**: Use the API endpoints in your web app
4. **Monitor Results**: Check console logs for API responses

## 💡 Quick Examples

**Check if claim is fake:**
```bash
curl -X POST http://localhost:5000/api/fact-check \
  -H "Content-Type: application/json" \
  -d '{"query": "5G causes coronavirus"}'
```

**Find evidence for/against claim:**
```bash
curl -X POST http://localhost:5000/api/evidence/search \
  -H "Content-Type: application/json" \
  -d '{"claim": "Climate change is a hoax", "max_results": 5}'
```

**Analyze suspicious text:**
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "SHOCKING! Doctors HATE this trick!"}'
```

## ✅ You're Ready!

Your fake news detection backend with Google Fact Check integration is now running!

🌐 API Base URL: `http://localhost:5000`
📖 Health Check: `http://localhost:5000/health`
🧪 Test Script: `python test_api.py`
