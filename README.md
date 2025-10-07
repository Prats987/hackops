# 🛡️ Fake News Detection System

A comprehensive full-stack fake news detection platform with 95.64% ML accuracy, combining multiple analysis methods including Machine Learning, Heuristic Analysis, NewsAPI, Reddit sentiment, and Google Fact Check.

## 🚀 Features

- **Machine Learning Analysis**: 95.64% accuracy with Logistic Regression
- **Heuristic Analysis**: Pattern-based fake news detection
- **Multi-source Verification**: NewsAPI, Reddit, Google Fact Check
- **Text/URL/Image Input**: OCR for image analysis
- **Real-time API**: RESTful backend with comprehensive analysis
- **Modern UI**: React frontend with TypeScript
- **Database Storage**: SQLite for analysis history

## 🏗️ Architecture

```
Frontend (React + TypeScript) ←→ Backend (Flask + Python)
                                        ↓
                        Comprehensive Analyzer
                              ↓
                    ┌─────────────────────────┐
                    │  Multiple Analysis      │
                    │  Methods:               │
                    │  • ML Model (95.64%)   │
                    │  • Heuristic Analysis   │
                    │  • NewsAPI Search       │
                    │  • Reddit Sentiment     │
                    │  • Google Fact Check    │
                    └─────────────────────────┘
                                        ↓
                              Results Storage (SQLite)
```

## 📊 System Components

### Backend Services
- `services/ml_analyzer.py` - Machine Learning model (Logistic Regression)
- `services/news_analyzer.py` - Heuristic analysis patterns
- `services/fact_checker.py` - Google Fact Check API integration
- `services/text_extractor.py` - URL/Image to text conversion
- `services/comprehensive_analyzer.py` - Main orchestrator
- `services/results_storage.py` - Database management

### Frontend Components
- `src/components/TextAnalysis.tsx` - Text input analysis
- `src/components/URLAnalysis.tsx` - URL analysis
- `src/components/ImageAnalysis.tsx` - Image/OCR analysis
- `src/components/Dashboard.tsx` - Analysis history dashboard
- `src/services/api.ts` - API service layer

## 🎯 ML Model Details

- **Algorithm**: Logistic Regression
- **Features**: TF-IDF with 50,000 features
- **N-grams**: (1,3) for better context capture
- **Accuracy**: 95.64% on test data
- **Dataset**: WELFake Dataset (72,134 samples)
- **Label Mapping**: 0 = REAL, 1 = FAKE

## 🔧 Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+
- Virtual environment

### Backend Setup
```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Add your API keys to .env

# Start backend
python app.py
```

### Frontend Setup
```bash
# Install dependencies
npm install

# Start frontend
npm run dev
```

### API Keys Required (Optional)
- `NEWS_API_KEY` - For NewsAPI integration
- `REDDIT_CLIENT_ID` & `REDDIT_CLIENT_SECRET` - For Reddit analysis
- `GOOGLE_FACT_CHECK_API_KEY` - For fact checking

## 🚀 Quick Start

1. **Clone the repository**
2. **Set up backend**: Follow backend setup instructions
3. **Set up frontend**: Follow frontend setup instructions
4. **Access the application**: http://localhost:3000

## 📱 Usage

1. **Text Analysis**: Enter news text directly
2. **URL Analysis**: Provide URL for article analysis
3. **Image Analysis**: Upload image with text for OCR analysis
4. **View Results**: Get comprehensive analysis with confidence scores

## 🧪 Testing

Test the system with these examples:

**Fake News (should detect as FAKE):**
- "SHOCKING: Scientists discover miracle cure that doctors don't want you to know!"
- "BREAKING: Obama secretly Muslim! Liberals hiding truth!"

**Real News (should detect as REAL):**
- "The Federal Reserve announced interest rates remain unchanged"
- "Weather forecast shows sunny skies with temperatures in the 70s"

## 📊 API Endpoints

- `POST /api/analyze` - Comprehensive analysis
- `GET /api/dashboard` - Dashboard statistics
- `GET /api/health` - Health check
- `POST /api/upload/image` - Image upload for OCR

## 🔍 Analysis Methods

1. **Machine Learning**: TF-IDF + Logistic Regression
2. **Heuristic**: Pattern matching, sentiment analysis
3. **NewsAPI**: Search for related articles
4. **Reddit**: Social sentiment analysis
5. **Fact Check**: Google Fact Check API verification

## 📈 Performance

- **ML Model Accuracy**: 95.64%
- **Analysis Speed**: ~2-5 seconds per request
- **Concurrent Users**: Supports multiple simultaneous analyses
- **Database**: SQLite for lightweight deployment

## 🛠️ Development

### Project Structure
```
├── services/           # Backend services
├── src/               # Frontend React app
├── ml.ipynb          # ML model training notebook
├── app.py            # Flask backend
├── requirements.txt  # Python dependencies
└── package.json      # Node.js dependencies
```

### Contributing
1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Support

For support and questions, please open an issue on GitHub.

---

**Built with ❤️ for combating fake news and misinformation**