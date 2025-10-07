import re
from datetime import datetime
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class NewsAnalyzer:
    """
    Service to analyze news content for fake news indicators
    Uses heuristic analysis and keyword detection
    """
    
    # Indicators of potentially fake news
    SUSPICIOUS_PHRASES = [
        'breaking news', 'shocking', 'unbelievable', 'you won\'t believe',
        'this will blow your mind', 'doctors hate', 'secret they don\'t want you to know',
        'mainstream media won\'t tell you', 'they don\'t want you to see',
        'click here', 'share this', 'before it\'s deleted'
    ]
    
    EMOTIONAL_WORDS = [
        'outrage', 'scandal', 'bombshell', 'explosive', 'devastating',
        'terrifying', 'shocking', 'alarming', 'dangerous', 'urgent'
    ]
    
    CREDIBILITY_INDICATORS = [
        'according to', 'research shows', 'study finds', 'expert says',
        'data shows', 'statistics', 'published in', 'peer-reviewed'
    ]
    
    def __init__(self):
        """Initialize the news analyzer"""
        pass
    
    def analyze(self, text: str) -> Dict:
        """
        Analyze text for fake news indicators
        
        Args:
            text: The news text to analyze
            
        Returns:
            Analysis result with verdict and confidence score
        """
        if not text or len(text.strip()) < 10:
            return {
                'verdict': 'INSUFFICIENT_DATA',
                'confidence_score': 0.0,
                'reasoning': ['Text too short for meaningful analysis'],
                'timestamp': datetime.utcnow().isoformat()
            }
        
        # Perform various analyses
        suspicious_count = self._count_suspicious_phrases(text)
        emotional_count = self._count_emotional_words(text)
        credibility_count = self._count_credibility_indicators(text)
        caps_ratio = self._calculate_caps_ratio(text)
        exclamation_count = text.count('!')
        
        # Calculate scores
        suspicious_score = min(suspicious_count * 10, 30)
        emotional_score = min(emotional_count * 5, 20)
        caps_score = min(caps_ratio * 100, 20)
        exclamation_score = min(exclamation_count * 2, 10)
        credibility_boost = min(credibility_count * 5, 20)
        
        # Total fake news score (0-100, higher = more likely fake)
        fake_score = suspicious_score + emotional_score + caps_score + exclamation_score - credibility_boost
        fake_score = max(0, min(100, fake_score))
        
        # Determine verdict
        verdict, reasoning = self._determine_verdict(
            fake_score, 
            suspicious_count, 
            emotional_count, 
            credibility_count,
            caps_ratio,
            exclamation_count
        )
        
        # Confidence score (0-1)
        confidence_score = fake_score / 100.0
        
        return {
            'verdict': verdict,
            'confidence_score': round(confidence_score, 2),
            'reasoning': reasoning,
            'metrics': {
                'suspicious_phrases': suspicious_count,
                'emotional_words': emotional_count,
                'credibility_indicators': credibility_count,
                'caps_ratio': round(caps_ratio, 3),
                'exclamation_marks': exclamation_count,
                'text_length': len(text)
            },
            'timestamp': datetime.utcnow().isoformat()
        }
    
    def _count_suspicious_phrases(self, text: str) -> int:
        """Count suspicious phrases in text"""
        text_lower = text.lower()
        count = sum(1 for phrase in self.SUSPICIOUS_PHRASES if phrase in text_lower)
        return count
    
    def _count_emotional_words(self, text: str) -> int:
        """Count emotional/sensational words in text"""
        text_lower = text.lower()
        count = sum(1 for word in self.EMOTIONAL_WORDS if word in text_lower)
        return count
    
    def _count_credibility_indicators(self, text: str) -> int:
        """Count credibility indicators in text"""
        text_lower = text.lower()
        count = sum(1 for indicator in self.CREDIBILITY_INDICATORS if indicator in text_lower)
        return count
    
    def _calculate_caps_ratio(self, text: str) -> float:
        """Calculate ratio of capital letters to total letters"""
        letters = [c for c in text if c.isalpha()]
        if not letters:
            return 0.0
        caps = [c for c in letters if c.isupper()]
        return len(caps) / len(letters)
    
    def _determine_verdict(
        self, 
        fake_score: float,
        suspicious_count: int,
        emotional_count: int,
        credibility_count: int,
        caps_ratio: float,
        exclamation_count: int
    ) -> tuple:
        """
        Determine verdict based on analysis metrics
        
        Returns:
            Tuple of (verdict, reasoning_list)
        """
        reasoning = []
        
        # Add specific reasoning
        if suspicious_count > 0:
            reasoning.append(f"Contains {suspicious_count} suspicious clickbait phrase(s)")
        
        if emotional_count > 2:
            reasoning.append(f"High use of emotional/sensational language ({emotional_count} instances)")
        
        if caps_ratio > 0.3:
            reasoning.append(f"Excessive use of capital letters ({int(caps_ratio*100)}%)")
        
        if exclamation_count > 5:
            reasoning.append(f"Excessive exclamation marks ({exclamation_count})")
        
        if credibility_count > 0:
            reasoning.append(f"Contains {credibility_count} credibility indicator(s) (positive)")
        else:
            reasoning.append("Lacks credible sources or references")
        
        # Determine verdict
        if fake_score >= 60:
            verdict = "LIKELY_FAKE"
            reasoning.insert(0, "High likelihood of misinformation")
        elif fake_score >= 40:
            verdict = "QUESTIONABLE"
            reasoning.insert(0, "Contains several fake news indicators")
        elif fake_score >= 20:
            verdict = "NEEDS_VERIFICATION"
            reasoning.insert(0, "Some suspicious elements detected")
        else:
            verdict = "LIKELY_RELIABLE"
            reasoning.insert(0, "Few fake news indicators detected")
        
        return verdict, reasoning
