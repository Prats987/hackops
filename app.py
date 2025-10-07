from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import asyncio
from dotenv import load_dotenv
from services.comprehensive_analyzer import ComprehensiveAnalyzer
from services.results_storage import ResultsStorage
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize services
comprehensive_analyzer = ComprehensiveAnalyzer()
results_storage = ResultsStorage()


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Fake News Detection API is running'
    }), 200


@app.route('/api/analyze', methods=['POST'])
def analyze_news():
    """
    Main endpoint to analyze news for fake content
    Accepts: text, URL, or image (for OCR)
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Extract input parameters
        text = data.get('text')
        url = data.get('url')
        image_path = data.get('image_path')  # For uploaded images
        user_id = data.get('user_id', 'anonymous')
        
        if not any([text, url, image_path]):
            return jsonify({'error': 'No valid input provided (text, url, or image_path required)'}), 400
        
        # Run comprehensive analysis
        logger.info(f"Running comprehensive analysis for user {user_id}")
        
        # Run async analysis in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                comprehensive_analyzer.analyze_comprehensive(text=text, url=url, image_path=image_path)
            )
        finally:
            loop.close()
        
        # Determine input type
        input_type = 'text' if text else ('url' if url else 'image')
        result['input_type'] = input_type
        
        # Store result
        try:
            result_id = results_storage.store_analysis_result(result, user_id)
            result['analysis_id'] = result_id
        except Exception as e:
            logger.error(f"Error storing result: {str(e)}")
            # Continue without storing
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error in analyze_news: {str(e)}")
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500


@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """Get dashboard data with statistics and timeline"""
    try:
        days = request.args.get('days', 30, type=int)
        dashboard_data = results_storage.get_dashboard_data(days)
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {str(e)}")
        return jsonify({'error': 'Failed to get dashboard data'}), 500


@app.route('/api/analysis/<int:analysis_id>', methods=['GET'])
def get_analysis(analysis_id):
    """Get specific analysis result by ID"""
    try:
        result = results_storage.get_analysis_by_id(analysis_id)
        if result:
            return jsonify(result), 200
        else:
            return jsonify({'error': 'Analysis not found'}), 404
            
    except Exception as e:
        logger.error(f"Error getting analysis {analysis_id}: {str(e)}")
        return jsonify({'error': 'Failed to get analysis'}), 500


@app.route('/api/user/<user_id>/analyses', methods=['GET'])
def get_user_analyses(user_id):
    """Get analyses for a specific user"""
    try:
        limit = request.args.get('limit', 50, type=int)
        analyses = results_storage.get_user_analyses(user_id, limit)
        return jsonify({'analyses': analyses}), 200
        
    except Exception as e:
        logger.error(f"Error getting user analyses: {str(e)}")
        return jsonify({'error': 'Failed to get user analyses'}), 500


@app.route('/api/samples', methods=['GET'])
def get_sample_analyses():
    """Get sample pre-analyzed results for demo purposes"""
    samples = [
        {
            'input_text': 'Scientists discover new Earth-like planet in nearby solar system',
            'input_type': 'text',
            'final_verdict': 'NEEDS_VERIFICATION',
            'overall_confidence': 0.65,
            'analysis_details': {
                'heuristic_analysis': {
                    'verdict': 'NEEDS_VERIFICATION',
                    'confidence_score': 0.30,
                    'metrics': {'credibility_indicators': 2, 'text_length': 67}
                }
            }
        },
        {
            'input_text': 'BREAKING: Aliens discovered living among us! Government hiding truth!',
            'input_type': 'text',
            'final_verdict': 'LIKELY_FAKE',
            'overall_confidence': 0.85,
            'analysis_details': {
                'heuristic_analysis': {
                    'verdict': 'LIKELY_FAKE',
                    'confidence_score': 0.85,
                    'metrics': {'suspicious_phrases': 3, 'emotional_words': 2, 'caps_ratio': 0.15}
                }
            }
        },
        {
            'input_text': 'New study published in Nature shows exercise improves mental health',
            'input_type': 'text',
            'final_verdict': 'LIKELY_RELIABLE',
            'overall_confidence': 0.75,
            'analysis_details': {
                'heuristic_analysis': {
                    'verdict': 'LIKELY_RELIABLE',
                    'confidence_score': 0.75,
                    'metrics': {'credibility_indicators': 3, 'text_length': 69}
                }
            }
        }
    ]
    return jsonify({'samples': samples}), 200


@app.route('/api/upload/image', methods=['POST'])
def upload_image():
    """Upload and process image for OCR analysis"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        upload_dir = 'uploads'
        os.makedirs(upload_dir, exist_ok=True)
        
        filename = f"{file.filename}_{int(asyncio.get_event_loop().time())}"
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        # Extract text from image
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            extracted = loop.run_until_complete(
                comprehensive_analyzer.text_extractor.extract_from_image(filepath)
            )
        finally:
            loop.close()
        
        # Clean up uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify({
            'extracted_text': extracted.get('text', ''),
            'confidence': extracted.get('confidence', 0.0)
        }), 200
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        return jsonify({'error': 'Failed to process image'}), 500


if __name__ == '__main__':
    # Check if required API keys are configured
    missing_keys = []
    if not os.getenv('GOOGLE_FACT_CHECK_API_KEY'):
        missing_keys.append('GOOGLE_FACT_CHECK_API_KEY')
    if not os.getenv('NEWS_API_KEY'):
        missing_keys.append('NEWS_API_KEY')
    if not os.getenv('REDDIT_CLIENT_ID'):
        missing_keys.append('REDDIT_CLIENT_ID')
    if not os.getenv('REDDIT_CLIENT_SECRET'):
        missing_keys.append('REDDIT_CLIENT_SECRET')
    
    if missing_keys:
        logger.warning(f"Missing API keys: {', '.join(missing_keys)}. Please configure them in .env file")
    
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    app.run(host='0.0.0.0', port=port, debug=debug)