import logging
import asyncio
import aiohttp
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import os
from .ml_analyzer import MLNewsAnalyzer
from .news_analyzer import NewsAnalyzer
from .fact_checker import FactCheckService
from .text_extractor import TextExtractor

logger = logging.getLogger(__name__)


class ComprehensiveAnalyzer:
    """
    Comprehensive fake news analyzer that combines multiple analysis methods:
    1. Text extraction (URL/Image -> Text)
    2. NewsAPI analysis
    3. Reddit sentiment analysis
    4. Google Fact Check
    5. ML Model prediction
    6. Heuristic analysis
    """
    
    def __init__(self):
        """Initialize all analysis services"""
        self.ml_analyzer = MLNewsAnalyzer(model_path="fake_news_model.pkl")
        self.news_analyzer = NewsAnalyzer()
        self.fact_checker = FactCheckService(api_key=os.getenv('GOOGLE_FACT_CHECK_API_KEY'))
        self.text_extractor = TextExtractor()
        
        # API keys
        self.news_api_key = os.getenv('NEWS_API_KEY')
        self.reddit_client_id = os.getenv('REDDIT_CLIENT_ID')
        self.reddit_client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        
    async def analyze_comprehensive(
        self, 
        text: str = None, 
        url: str = None, 
        image_path: str = None
    ) -> Dict:
        """
        Comprehensive analysis pipeline
        
        Args:
            text: Direct text input
            url: URL to analyze
            image_path: Path to image for OCR
            
        Returns:
            Combined analysis results
        """
        try:
            # Step 1: Extract text from input
            extracted_text = await self._extract_text(text, url, image_path)
            if not extracted_text:
                return self._error_response("No text could be extracted from input")
            
            # Step 2: Run parallel analysis
            analysis_tasks = [
                self._analyze_with_ml(extracted_text),
                self._analyze_with_heuristics(extracted_text),
                self._analyze_with_newsapi(extracted_text),
                self._analyze_with_reddit(extracted_text),
                self._analyze_with_factcheck(extracted_text)
            ]
            
            results = await asyncio.gather(*analysis_tasks, return_exceptions=True)
            
            # Step 3: Combine results
            combined_result = self._combine_results(extracted_text, results)
            
            return combined_result
            
        except Exception as e:
            logger.error(f"Error in comprehensive analysis: {str(e)}")
            return self._error_response(f"Analysis failed: {str(e)}")
    
    async def _extract_text(self, text: str, url: str, image_path: str) -> Optional[str]:
        """Extract text from various input sources"""
        if text:
            return text.strip()
        
        if url:
            try:
                extracted = await self.text_extractor.extract_from_url(url)
                return extracted.get('text', '') if extracted else ''
            except Exception as e:
                logger.error(f"URL extraction failed: {str(e)}")
                return ''
        
        if image_path:
            try:
                extracted = await self.text_extractor.extract_from_image(image_path)
                return extracted.get('text', '') if extracted else ''
            except Exception as e:
                logger.error(f"Image extraction failed: {str(e)}")
                return ''
        
        return None
    
    async def _analyze_with_ml(self, text: str) -> Dict:
        """Analyze with ML model"""
        try:
            result = self.ml_analyzer.predict(text)
            # Ensure method field is present
            if result and 'method' not in result:
                result['method'] = 'machine_learning'
            return result
        except Exception as e:
            logger.error(f"ML analysis failed: {str(e)}")
            return {'error': str(e), 'method': 'machine_learning'}
    
    async def _analyze_with_heuristics(self, text: str) -> Dict:
        """Analyze with heuristic methods"""
        try:
            result = self.news_analyzer.analyze(text)
            # Ensure method field is present
            if result and 'method' not in result:
                result['method'] = 'heuristic'
            return result
        except Exception as e:
            logger.error(f"Heuristic analysis failed: {str(e)}")
            return {'error': str(e), 'method': 'heuristic'}
    
    async def _analyze_with_newsapi(self, text: str) -> Dict:
        """Analyze with NewsAPI"""
        try:
            if not self.news_api_key:
                return {'error': 'NewsAPI key not configured', 'method': 'newsapi'}
            
            # Extract key phrases for NewsAPI search
            key_phrases = self._extract_key_phrases(text)
            
            async with aiohttp.ClientSession() as session:
                results = []
                for phrase in key_phrases[:3]:  # Limit to top 3 phrases
                    url = f"https://newsapi.org/v2/everything"
                    params = {
                        'q': phrase,
                        'apiKey': self.news_api_key,
                        'language': 'en',
                        'sortBy': 'relevancy',
                        'pageSize': 5
                    }
                    
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            results.extend(data.get('articles', []))
                
                return {
                    'method': 'newsapi',
                    'articles_found': len(results),
                    'articles': results[:10],  # Limit to 10 articles
                    'timestamp': datetime.utcnow().isoformat()
                }
        except Exception as e:
            logger.error(f"NewsAPI analysis failed: {str(e)}")
            return {'error': str(e), 'method': 'newsapi'}
    
    async def _analyze_with_reddit(self, text: str) -> Dict:
        """Analyze with Reddit sentiment"""
        try:
            if not self.reddit_client_id or not self.reddit_client_secret:
                return {'error': 'Reddit credentials not configured', 'method': 'reddit'}
            
            # Extract key phrases for Reddit search
            key_phrases = self._extract_key_phrases(text)
            
            # Get Reddit access token
            access_token = await self._get_reddit_token()
            if not access_token:
                return {'error': 'Failed to get Reddit access token', 'method': 'reddit'}
            
            headers = {'Authorization': f'bearer {access_token}'}
            
            async with aiohttp.ClientSession() as session:
                results = []
                for phrase in key_phrases[:2]:  # Limit to top 2 phrases
                    url = f"https://oauth.reddit.com/search"
                    params = {
                        'q': phrase,
                        'sort': 'relevance',
                        'limit': 10,
                        'type': 'link'
                    }
                    
                    async with session.get(url, params=params, headers=headers) as response:
                        if response.status == 200:
                            data = await response.json()
                            posts = data.get('data', {}).get('children', [])
                            results.extend([post['data'] for post in posts])
                
                # Analyze sentiment of Reddit posts
                sentiment_score = self._analyze_reddit_sentiment(results)
                
                return {
                    'method': 'reddit',
                    'posts_found': len(results),
                    'posts': results[:5],  # Limit to 5 posts
                    'sentiment_score': sentiment_score,
                    'timestamp': datetime.utcnow().isoformat()
                }
        except Exception as e:
            logger.error(f"Reddit analysis failed: {str(e)}")
            return {'error': str(e), 'method': 'reddit'}
    
    async def _analyze_with_factcheck(self, text: str) -> Dict:
        """Analyze with Google Fact Check"""
        try:
            # Call the correct method and handle sync function
            result = self.fact_checker.get_fact_checks(text)
            return {
                'method': 'factcheck',
                'result': result,
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Fact check analysis failed: {str(e)}")
            return {'error': str(e), 'method': 'factcheck'}
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases from text for API searches"""
        # Simple keyword extraction (can be enhanced with NLP)
        words = text.lower().split()
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}
        keywords = [word for word in words if word not in stop_words and len(word) > 3]
        
        # Create phrases (2-3 words)
        phrases = []
        for i in range(len(keywords) - 1):
            phrase = f"{keywords[i]} {keywords[i+1]}"
            phrases.append(phrase)
        
        return phrases[:10]  # Return top 10 phrases
    
    async def _get_reddit_token(self) -> Optional[str]:
        """Get Reddit OAuth access token"""
        try:
            async with aiohttp.ClientSession() as session:
                data = {
                    'grant_type': 'client_credentials'
                }
                auth = aiohttp.BasicAuth(self.reddit_client_id, self.reddit_client_secret)
                
                async with session.post('https://www.reddit.com/api/v1/access_token', 
                                      data=data, auth=auth) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('access_token')
        except Exception as e:
            logger.error(f"Failed to get Reddit token: {str(e)}")
        return None
    
    def _analyze_reddit_sentiment(self, posts: List[Dict]) -> float:
        """Simple sentiment analysis of Reddit posts"""
        if not posts:
            return 0.0
        
        # Simple sentiment based on upvote ratio and controversiality
        total_score = 0
        count = 0
        
        for post in posts:
            score = post.get('score', 0)
            upvote_ratio = post.get('upvote_ratio', 0.5)
            controversial = post.get('controversiality', 0)
            
            # Calculate sentiment score (higher = more positive/reliable)
            sentiment = (upvote_ratio - 0.5) * 2  # Convert to -1 to 1 range
            sentiment -= controversial * 0.1  # Reduce score for controversial posts
            
            total_score += sentiment
            count += 1
        
        return total_score / count if count > 0 else 0.0
    
    def _combine_results(self, text: str, results: List[Dict]) -> Dict:
        """Combine all analysis results into final verdict"""
        # Separate successful results from errors
        ml_result = None
        heuristic_result = None
        newsapi_result = None
        reddit_result = None
        factcheck_result = None
        
        for result in results:
            if isinstance(result, Exception):
                continue
                
            method = result.get('method', 'unknown')
            if method == 'machine_learning':
                ml_result = result
            elif method == 'heuristic':
                heuristic_result = result
            elif method == 'newsapi':
                newsapi_result = result
            elif method == 'reddit':
                reddit_result = result
            elif method == 'factcheck':
                factcheck_result = result
        
        # Calculate combined confidence score
        confidence_scores = []
        
        if ml_result and 'confidence_score' in ml_result:
            confidence_scores.append(ml_result['confidence_score'])
        
        if heuristic_result and 'confidence_score' in heuristic_result:
            confidence_scores.append(heuristic_result['confidence_score'])
        
        # Determine final verdict
        final_verdict = self._determine_final_verdict(
            ml_result, heuristic_result, newsapi_result, reddit_result, factcheck_result
        )
        
        # Calculate overall confidence
        overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.5
        
        return {
            'input_text': text[:500] + "..." if len(text) > 500 else text,
            'final_verdict': final_verdict,
            'overall_confidence': round(overall_confidence, 2),
            'analysis_details': {
                'ml_analysis': ml_result,
                'heuristic_analysis': heuristic_result,
                'newsapi_analysis': newsapi_result,
                'reddit_analysis': reddit_result,
                'factcheck_analysis': factcheck_result
            },
            'timestamp': datetime.utcnow().isoformat(),
            'analysis_methods_used': [r.get('method', 'unknown') for r in results if not isinstance(r, Exception)]
        }
    
    def _determine_final_verdict(self, ml_result, heuristic_result, newsapi_result, reddit_result, factcheck_result) -> str:
        """Determine final verdict based on all analysis results"""
        verdicts = []
        weights = []
        
        # ML model verdict (weight: 0.4)
        if ml_result and 'verdict' in ml_result:
            ml_verdict = ml_result['verdict']
            if ml_verdict == 'LIKELY_FAKE':
                verdicts.append(1)  # 1 = fake
            elif ml_verdict == 'LIKELY_RELIABLE':
                verdicts.append(0)  # 0 = real
            else:
                verdicts.append(0.5)  # 0.5 = uncertain
            weights.append(0.4)
        
        # Heuristic analysis verdict (weight: 0.3)
        if heuristic_result and 'verdict' in heuristic_result:
            heuristic_verdict = heuristic_result['verdict']
            if heuristic_verdict == 'LIKELY_FAKE':
                verdicts.append(1)
            elif heuristic_verdict == 'LIKELY_RELIABLE':
                verdicts.append(0)
            else:
                verdicts.append(0.5)
            weights.append(0.3)
        
        # Fact check result (weight: 0.2)
        if factcheck_result and 'result' in factcheck_result:
            factcheck_data = factcheck_result['result']
            if factcheck_data and len(factcheck_data) > 0:
                # If fact check found claims, weight towards fake
                verdicts.append(0.7)
            else:
                # No fact check claims found, neutral
                verdicts.append(0.5)
            weights.append(0.2)
        
        # NewsAPI and Reddit sentiment (weight: 0.1 combined)
        if newsapi_result or reddit_result:
            sentiment_score = 0.5  # Default neutral
            
            if reddit_result and 'sentiment_score' in reddit_result:
                sentiment_score = max(0, min(1, reddit_result['sentiment_score'] * 0.5 + 0.5))
            
            verdicts.append(sentiment_score)
            weights.append(0.1)
        
        # Calculate weighted average
        if verdicts and weights:
            weighted_sum = sum(v * w for v, w in zip(verdicts, weights))
            total_weight = sum(weights)
            final_score = weighted_sum / total_weight
            
            if final_score >= 0.7:
                return "LIKELY_FAKE"
            elif final_score >= 0.6:
                return "QUESTIONABLE"
            elif final_score >= 0.4:
                return "NEEDS_VERIFICATION"
            else:
                return "LIKELY_RELIABLE"
        
        return "INSUFFICIENT_DATA"
    
    def _error_response(self, error_message: str) -> Dict:
        """Return standardized error response"""
        return {
            'error': error_message,
            'final_verdict': 'ERROR',
            'overall_confidence': 0.0,
            'timestamp': datetime.utcnow().isoformat()
        }
