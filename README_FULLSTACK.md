# Fake News Detection Platform - Full Stack Implementation

A comprehensive fake news detection system that combines multiple analysis methods including machine learning, heuristic analysis, fact-checking, and social media sentiment analysis.

## 🚀 Features

### Backend Capabilities
- **Multi-Modal Input Processing**: Text, URL, and Image (OCR) analysis
- **Comprehensive Analysis Pipeline**:
  - Machine Learning model trained on WELFake dataset
  - Heuristic analysis with linguistic patterns
  - NewsAPI integration for related articles
  - Reddit sentiment analysis
  - Google Fact Check API integration
- **Results Storage**: SQLite database with dashboard statistics
- **RESTful API**: Clean endpoints for frontend integration

### Frontend Features
- **Modern React UI**: Built with TypeScript, Tailwind CSS, and Radix UI
- **Authentication System**: Login and user management
- **Three Analysis Types**:
  - Text Analysis: Direct text input
  - URL Analysis: Extract and analyze web content
  - Image Analysis: OCR text extraction and analysis
- **Real-time Dashboard**: Statistics, timeline graphs, and analysis history
- **Responsive Design**: Works on desktop and mobile devices

## 🛠️ Technology Stack

### Backend
- **Python Flask**: Web framework
- **Machine Learning**: Scikit-learn, Pandas, NumPy
- **Text Processing**: NLTK, newspaper3k, pytesseract
- **APIs**: NewsAPI, Reddit API, Google Fact Check API
- **Database**: SQLite with results storage
- **Async Processing**: aiohttp for concurrent API calls

### Frontend
- **React 18**: Modern React with TypeScript
- **UI Framework**: Radix UI components with Tailwind CSS
- **State Management**: React hooks and context
- **Animations**: Framer Motion
- **Build Tool**: Vite for fast development

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn
- API Keys for:
  - Google Fact Check API
  - NewsAPI
  - Reddit API (optional)

## 🚀 Quick Start

### 1. Clone and Setup Backend

```bash
# Activate virtual environment
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install Python dependencies
pip install -r requirements.txt

# Install additional ML dependencies
pip install pandas numpy matplotlib seaborn scikit-learn jupyter nltk aiohttp newspaper3k pytesseract
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```env
# API Keys
GOOGLE_FACT_CHECK_API_KEY=your_google_fact_check_api_key
NEWS_API_KEY=your_news_api_key
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret

# Server Configuration
PORT=5000
FLASK_ENV=development
```

### 3. Setup Frontend

```bash
# Install frontend dependencies
npm install

# Create environment file for frontend
echo "REACT_APP_API_URL=http://localhost:5000" > .env.local
```

### 4. Start the Application

#### Option 1: Use the provided startup scripts

**Windows:**
```bash
# Run the batch file
start_fullstack.bat

# Or PowerShell
start_fullstack.ps1
```

**Manual Start:**
```bash
# Terminal 1 - Backend
.venv\Scripts\activate
python app.py

# Terminal 2 - Frontend
npm run dev
```

### 5. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5000
- **Health Check**: http://localhost:5000/health

## 📊 API Endpoints

### Core Analysis
- `POST /api/analyze` - Analyze text, URL, or image
- `POST /api/upload/image` - Upload image for OCR analysis

### Dashboard & History
- `GET /api/dashboard?days=30` - Get dashboard statistics
- `GET /api/analysis/{id}` - Get specific analysis result
- `GET /api/user/{user_id}/analyses` - Get user's analysis history

### Health
- `GET /health` - API health check

## 🔍 Analysis Pipeline

### 1. Input Processing
- **Text**: Direct analysis
- **URL**: Extract content using newspaper3k
- **Image**: OCR text extraction using pytesseract

### 2. Multi-Method Analysis
- **ML Model**: Trained on WELFake dataset for binary classification
- **Heuristic Analysis**: Linguistic patterns, emotional language, credibility indicators
- **NewsAPI**: Search for related articles and cross-reference
- **Reddit Analysis**: Sentiment analysis from social media discussions
- **Fact Check**: Google Fact Check API for verified claims

### 3. Result Combination
- Weighted scoring system combining all methods
- Final verdict: LIKELY_FAKE, LIKELY_RELIABLE, QUESTIONABLE, NEEDS_VERIFICATION
- Confidence score and detailed reasoning

## 📈 Dashboard Features

- **Overall Statistics**: Total analyses, fake/real counts
- **Timeline Graph**: Analysis trends over time
- **Recent Analyses**: Latest analysis results
- **Method Performance**: Success rates of different analysis methods

## 🧪 Testing the System

### 1. Text Analysis Test
```json
POST /api/analyze
{
  "text": "Scientists have discovered a new planet that could support human life.",
  "user_id": "test_user"
}
```

### 2. URL Analysis Test
```json
POST /api/analyze
{
  "url": "https://example-news-site.com/article",
  "user_id": "test_user"
}
```

### 3. Dashboard Data
```bash
GET /api/dashboard?days=7
```

## 🔧 Development

### Backend Development
```bash
# Run with auto-reload
FLASK_ENV=development python app.py

# Run ML training notebook
jupyter notebook ml.ipynb
```

### Frontend Development
```bash
# Start development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 📁 Project Structure

```
bc/
├── app.py                          # Main Flask application
├── services/
│   ├── comprehensive_analyzer.py   # Core analysis pipeline
│   ├── results_storage.py         # Database operations
│   ├── ml_analyzer.py             # ML model integration
│   ├── fact_checker.py            # Google Fact Check API
│   ├── news_analyzer.py           # Heuristic analysis
│   └── text_extractor.py          # URL/Image text extraction
├── src/                           # Frontend React application
│   ├── components/
│   │   ├── TextAnalysis.tsx       # Text analysis component
│   │   ├── URLAnalysis.tsx        # URL analysis component
│   │   ├── ImageAnalysis.tsx      # Image analysis component
│   │   ├── Dashboard.tsx          # Main dashboard
│   │   └── ...
│   ├── services/
│   │   └── api.ts                 # API service layer
│   └── ...
├── ml.ipynb                       # ML training notebook
├── WELFake_Dataset.csv            # Training dataset
└── start_fullstack.bat            # Startup script
```

## 🚨 Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure all required API keys are set in `.env`
2. **Port Conflicts**: Change ports in app.py (backend) and vite.config.ts (frontend)
3. **Python Dependencies**: Make sure virtual environment is activated
4. **Node Dependencies**: Run `npm install` if frontend fails to start
5. **Database Issues**: Delete `analysis_results.db` to reset database

### Debug Mode
```bash
# Backend debug
FLASK_ENV=development python app.py

# Frontend debug
npm run dev
```

## 🔐 Security Notes

- API keys should be kept secure and not committed to version control
- Use environment variables for all sensitive configuration
- Consider implementing rate limiting for production use
- Validate all user inputs on both frontend and backend

## 📝 License

This project is for educational and research purposes. Please ensure compliance with API terms of service for all external services used.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check console logs for detailed error messages
4. Ensure all dependencies are properly installed

---

**Ready to detect fake news with confidence!** 🛡️
