# Setup Guide - Fake News Detection Backend

## Quick Start Guide

Follow these steps to get the backend up and running:

### Step 1: Get Google Fact Check API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Fact Check Tools API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Fact Check Tools API"
   - Click "Enable"
4. Create credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "API Key"
   - Copy your API key
   - (Optional) Restrict the key to only Fact Check Tools API

### Step 2: Install Tesseract OCR

**Windows:**
1. Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer (choose default installation path recommended)
3. Add to PATH or update `services/text_extractor.py` with installation path

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

### Step 3: Install Python Dependencies

1. **Create virtual environment:**
```bash
python -m venv venv
```

2. **Activate virtual environment:**

Windows:
```bash
venv\Scripts\activate
```

Linux/Mac:
```bash
source venv/bin/activate
```

3. **Install packages:**
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

1. **Copy the example file:**
```bash
cp .env.example .env
```

2. **Edit `.env` file:**
```env
GOOGLE_FACT_CHECK_API_KEY=your_actual_api_key_here
FLASK_ENV=development
PORT=5000
```

### Step 5: Run the Application

**Development mode:**
```bash
python app.py
```

**Or using the run script:**
```bash
python run.py
```

The server will start at `http://localhost:5000`

### Step 6: Test the API

**Option 1: Using the test script**
```bash
python test_api.py
```

**Option 2: Using curl**
```bash
curl http://localhost:5000/health
```

**Option 3: Using a browser**
Navigate to: `http://localhost:5000/health`

## Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Tesseract OCR installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed
- [ ] `.env` file created with API key
- [ ] Server starts without errors
- [ ] `/health` endpoint returns success
- [ ] Test script runs successfully

## Common Issues

### Issue: "GOOGLE_FACT_CHECK_API_KEY not set"
**Solution:** Make sure you created `.env` file and added your API key

### Issue: "pytesseract.pytesseract.TesseractNotFoundError"
**Solution:** 
- Verify Tesseract is installed
- Update path in `services/text_extractor.py`:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Issue: "ModuleNotFoundError"
**Solution:** Make sure virtual environment is activated and run:
```bash
pip install -r requirements.txt
```

### Issue: "Port already in use"
**Solution:** Change the port in `.env`:
```env
PORT=5001
```

## Next Steps

Once the backend is running:

1. **Test with Postman or similar tools**
   - Import the API endpoints
   - Try different input types (text, URL, image)

2. **Integrate with your frontend**
   - Use the provided API endpoints
   - Handle the response format

3. **Monitor logs**
   - Check console for any errors
   - Review API responses

## Production Deployment

For production deployment:

1. **Use Gunicorn:**
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

2. **Set production environment:**
```env
FLASK_ENV=production
```

3. **Use HTTPS** (configure reverse proxy like Nginx)

4. **Set up monitoring and logging**

5. **Configure rate limiting** (use Flask-Limiter)

## Support

If you encounter issues:
1. Check the logs in the console
2. Verify all prerequisites are installed
3. Review the main README.md for detailed documentation
4. Check API key is valid and has correct permissions
