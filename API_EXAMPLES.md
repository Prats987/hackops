# API Usage Examples

Complete examples for using the Fake News Detection API with Google Fact Check integration.

## Table of Contents
- [Basic Text Analysis](#basic-text-analysis)
- [URL Analysis](#url-analysis)
- [Image OCR Analysis](#image-ocr-analysis)
- [Fact Checking](#fact-checking)
- [Evidence Search](#evidence-search)
- [Response Examples](#response-examples)

---

## Basic Text Analysis

### Example 1: Suspicious News Article

**Request:**
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "text": "BREAKING NEWS! Doctors are SHOCKED by this miracle weight loss pill that DESTROYS fat instantly! Click here before the government bans it!"
  }'
```

**Python:**
```python
import requests

url = "http://localhost:5000/api/analyze"
data = {
    "text": "BREAKING NEWS! Doctors are SHOCKED by this miracle weight loss pill..."
}

response = requests.post(url, json=data)
print(response.json())
```

**Expected Response:**
```json
{
  "verdict": "LIKELY_FAKE",
  "confidence_score": 0.82,
  "reasoning": [
    "High likelihood of misinformation",
    "Contains 3 suspicious clickbait phrase(s)",
    "Excessive use of capital letters (45%)",
    "Lacks credible sources or references"
  ],
  "evidence": {
    "fact_checks": [],
    "total_sources": 0
  }
}
```

---

### Example 2: Credible News Article

**Request:**
```json
{
  "text": "According to a study published in Nature, researchers at MIT have developed a new method for carbon capture. The peer-reviewed research shows promising results in laboratory conditions. Dr. Smith, lead author, states that further testing is needed."
}
```

**Expected Response:**
```json
{
  "verdict": "LIKELY_RELIABLE",
  "confidence_score": 0.15,
  "reasoning": [
    "Few fake news indicators detected",
    "Contains 4 credibility indicator(s) (positive)"
  ]
}
```

---

## URL Analysis

### Example: Analyze News from URL

**Request:**
```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.bbc.com/news/science-environment-12345"
  }'
```

**Python:**
```python
import requests

response = requests.post(
    "http://localhost:5000/api/analyze",
    json={"url": "https://www.bbc.com/news/science-environment-12345"}
)
result = response.json()

print(f"Verdict: {result['verdict']}")
print(f"Confidence: {result['confidence_score']}")
print(f"Evidence Sources: {result['evidence']['total_sources']}")
```

---

## Image OCR Analysis

### Example: Extract and Analyze Text from Screenshot

**Request:**
```json
{
  "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAUA..."
}
```

**Python (with file upload):**
```python
import requests
import base64

# Read and encode image
with open("news_screenshot.png", "rb") as image_file:
    encoded_image = base64.b64encode(image_file.read()).decode('utf-8')

# Send request
response = requests.post(
    "http://localhost:5000/api/analyze",
    json={
        "image": f"data:image/png;base64,{encoded_image}"
    }
)

print(response.json())
```

---

## Fact Checking

### Example 1: Check COVID-19 Claim

**Request:**
```bash
curl -X POST http://localhost:5000/api/fact-check \
  -H "Content-Type: application/json" \
  -d '{
    "query": "COVID-19 vaccines contain microchips",
    "language": "en"
  }'
```

**Response:**
```json
{
  "claims": [
    {
      "claim_text": "Covid-19 vaccines contain microchips",
      "claimant": "Social Media Users",
      "claim_date": "2021-01-15",
      "reviews": [
        {
          "publisher_name": "FactCheck.org",
          "publisher_site": "factcheck.org",
          "url": "https://www.factcheck.org/...",
          "title": "No, COVID-19 Vaccines Don't Contain Microchips",
          "rating": "False",
          "rating_category": "FALSE",
          "review_date": "2021-01-20"
        },
        {
          "publisher_name": "Reuters Fact Check",
          "url": "https://www.reuters.com/...",
          "rating": "False",
          "rating_category": "FALSE"
        }
      ],
      "review_count": 2,
      "overall_rating": "False",
      "rating_category": "FALSE"
    }
  ],
  "total_count": 1
}
```

---

### Example 2: Check Climate Change Claim

**Request:**
```json
{
  "query": "97% of climate scientists agree on human-caused climate change",
  "language": "en"
}
```

**Response:**
```json
{
  "claims": [
    {
      "claim_text": "97% of climate scientists agree humans are causing global warming",
      "reviews": [
        {
          "publisher_name": "Climate Feedback",
          "rating": "Accurate",
          "rating_category": "TRUE"
        }
      ],
      "overall_rating": "True"
    }
  ]
}
```

---

## Evidence Search

### Example: Search for Supporting/Contradicting Evidence

**Request:**
```bash
curl -X POST http://localhost:5000/api/evidence/search \
  -H "Content-Type: application/json" \
  -d '{
    "claim": "5G towers cause coronavirus",
    "max_results": 10
  }'
```

**Response:**
```json
{
  "supporting": [],
  "contradicting": [
    {
      "claim_text": "5G causes coronavirus",
      "reviews": [
        {
          "publisher_name": "Full Fact",
          "rating": "False",
          "rating_category": "FALSE",
          "url": "https://fullfact.org/..."
        }
      ]
    },
    {
      "claim_text": "5G networks spread COVID-19",
      "reviews": [
        {
          "publisher_name": "AFP Fact Check",
          "rating": "False",
          "rating_category": "FALSE"
        }
      ]
    }
  ],
  "mixed": [],
  "summary": {
    "supporting_count": 0,
    "contradicting_count": 2,
    "mixed_count": 0,
    "total_count": 2
  }
}
```

---

## Response Examples

### Complete Analysis Response

**Full response structure from `/api/analyze` endpoint:**

```json
{
  "source_type": "direct_text",
  "extracted_text": "Scientists have discovered...",
  "verdict": "QUESTIONABLE",
  "confidence_score": 0.55,
  "reasoning": [
    "Contains several fake news indicators",
    "Contains 1 suspicious clickbait phrase(s)",
    "High use of emotional/sensational language (2 instances)",
    "Contains 1 credibility indicator(s) (positive)"
  ],
  "evidence": {
    "fact_checks": [
      {
        "claim_text": "Similar claim about scientific discovery",
        "claimant": "Various websites",
        "reviews": [
          {
            "publisher_name": "Snopes",
            "url": "https://www.snopes.com/...",
            "rating": "Mixture",
            "rating_category": "MIXED"
          }
        ]
      }
    ],
    "total_sources": 1,
    "supporting_articles": [],
    "contradicting_articles": [],
    "mixed_articles": [...]
  },
  "metadata": {
    "analyzed_at": "2025-10-05T19:05:42.123456Z",
    "text_length": 245,
    "language": "en"
  }
}
```

---

## Error Responses

### Missing Parameters
```json
{
  "error": "No data provided"
}
```

### Invalid API Key
```json
{
  "claims": [],
  "total_count": 0,
  "error": "API key not configured"
}
```

### Network Error
```json
{
  "error": "Analysis failed: Connection timeout"
}
```

---

## Integration Examples

### JavaScript (Fetch API)
```javascript
async function analyzeNews(text) {
  const response = await fetch('http://localhost:5000/api/analyze', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ text })
  });
  
  const result = await response.json();
  console.log('Verdict:', result.verdict);
  console.log('Confidence:', result.confidence_score);
  console.log('Evidence sources:', result.evidence.total_sources);
  
  return result;
}

// Usage
analyzeNews("Breaking news about miracle cure!");
```

### React Component
```javascript
import { useState } from 'react';

function NewsAnalyzer() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const analyzeNews = async (text) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error('Error:', error);
    }
    setLoading(false);
  };

  return (
    <div>
      {result && (
        <div>
          <h2>Verdict: {result.verdict}</h2>
          <p>Confidence: {result.confidence_score}</p>
          <p>Sources: {result.evidence.total_sources}</p>
        </div>
      )}
    </div>
  );
}
```

---

## Tips

1. **Rate Limiting**: Google Fact Check API has rate limits. Cache results when possible.

2. **Language Support**: Specify language code for better results:
   ```json
   {"query": "...", "language": "es"}  // Spanish
   ```

3. **Error Handling**: Always check for errors in the response:
   ```python
   if 'error' in result:
       print(f"Error: {result['error']}")
   ```

4. **Pagination**: For large result sets, use max_results parameter:
   ```json
   {"claim": "...", "max_results": 5}
   ```

5. **Evidence Quality**: Check `review_count` to see how many fact-checkers reviewed the claim.
