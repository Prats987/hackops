import pickle
import logging
from typing import Dict
from datetime import datetime
import os

logger = logging.getLogger(__name__)


class MLNewsAnalyzer:
    """
    Machine Learning based news analyzer using a trained model from pickle file
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize the ML analyzer
        
        Args:
            model_path: Path to the pickle file containing the trained model
        """
        self.model = None
        self.vectorizer = None
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            logger.warning(f"Model file not found at {model_path}")
    
    def load_model(self, model_path: str):
        """
        Load the trained model from pickle file
        
        Args:
            model_path: Path to the pickle file
        """
        try:
            with open(model_path, 'rb') as f:
                data = pickle.load(f)
            
            # Handle different pickle file structures
            if isinstance(data, dict):
                # If pickle contains both model and vectorizer
                self.model = data.get('model')
                self.vectorizer = data.get('vectorizer')
            else:
                # If pickle contains just the model
                self.model = data
            
            logger.info(f"Model loaded successfully from {model_path}")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def predict(self, text: str) -> Dict:
        """
        Predict if news is fake or real using the ML model
        
        Args:
            text: The news text to analyze
            
        Returns:
            Prediction result with verdict and confidence
        """
        if not self.model:
            return {
                'error': 'Model not loaded',
                'verdict': 'UNKNOWN',
                'confidence_score': 0.0
            }
        
        try:
            # Vectorize text if vectorizer is available
            if self.vectorizer:
                text_vectorized = self.vectorizer.transform([text])
            else:
                # Use text directly if no vectorizer
                text_vectorized = [text]
            
            # Get prediction
            prediction = self.model.predict(text_vectorized)[0]
            
            # Get probability if available
            confidence = 0.5
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(text_vectorized)[0]
                confidence = max(probabilities)
            
            # Determine verdict (assuming 0 = real, 1 = fake)
            verdict = "LIKELY_FAKE" if prediction == 1 else "LIKELY_RELIABLE"
            
            return {
                'verdict': verdict,
                'confidence_score': round(confidence, 2),
                'prediction': int(prediction),
                'method': 'machine_learning',
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            return {
                'error': str(e),
                'verdict': 'ERROR',
                'confidence_score': 0.0
            }
