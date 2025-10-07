import requests
import logging
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class FactCheckService:
    """
    Service to interact with Google Fact Check Tools API
    Documentation: https://developers.google.com/fact-check/tools/api/reference/rest/v1alpha1/claims/search
    """
    
    BASE_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
    
    RATING_CATEGORIES = {
        'TRUE': ['true', 'correct', 'accurate', 'verified', 'confirmed'],
        'MOSTLY_TRUE': ['mostly true', 'mostly correct', 'mostly accurate'],
        'MIXED': ['mixed', 'half true', 'partially true', 'partially false'],
        'MOSTLY_FALSE': ['mostly false', 'mostly incorrect', 'misleading'],
        'FALSE': ['false', 'incorrect', 'inaccurate', 'fake', 'debunked', 'refuted'],
        'UNVERIFIED': ['unverified', 'unproven', 'unsupported', 'no evidence'],
    }
    
    def __init__(self, api_key: str):
        """
        Initialize the Fact Check Service
        
        Args:
            api_key: Google Fact Check API key
        """
        self.api_key = api_key
        if not self.api_key:
            logger.warning("Google Fact Check API key not provided")
    
    def get_fact_checks(self, query: str, language_code: str = 'en', max_age_days: int = None) -> Dict:
        """
        Search for fact checks related to a query
        
        Args:
            query: The claim or query to search for
            language_code: Language code (e.g., 'en', 'es', 'fr')
            max_age_days: Maximum age of fact checks in days
            
        Returns:
            Dictionary containing fact check results
        """
        if not self.api_key:
            return {
                'claims': [],
                'total_count': 0,
                'error': 'API key not configured'
            }
        
        try:
            params = {
                'key': self.api_key,
                'query': query,
                'languageCode': language_code
            }
            
            if max_age_days:
                params['maxAgeDays'] = max_age_days
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Process and structure the results
            claims = self._process_claims(data.get('claims', []))
            
            return {
                'claims': claims,
                'total_count': len(claims),
                'query': query,
                'language': language_code,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching fact checks: {str(e)}")
            return {
                'claims': [],
                'total_count': 0,
                'error': str(e)
            }
    
    def _process_claims(self, claims: List[Dict]) -> List[Dict]:
        """
        Process and structure claim data from API response
        
        Args:
            claims: Raw claims data from API
            
        Returns:
            Processed claims with structured information
        """
        processed_claims = []
        
        for claim in claims:
            claim_text = claim.get('text', '')
            claimant = claim.get('claimant', 'Unknown')
            claim_date = claim.get('claimDate', '')
            
            # Process claim reviews
            reviews = []
            for review in claim.get('claimReview', []):
                publisher = review.get('publisher', {})
                rating = review.get('textualRating', '')
                
                # Categorize rating
                rating_category = self._categorize_rating(rating)
                
                review_data = {
                    'publisher_name': publisher.get('name', 'Unknown'),
                    'publisher_site': publisher.get('site', ''),
                    'url': review.get('url', ''),
                    'title': review.get('title', ''),
                    'rating': rating,
                    'rating_category': rating_category,
                    'language': review.get('languageCode', 'en'),
                    'review_date': review.get('reviewDate', '')
                }
                reviews.append(review_data)
            
            # Determine overall rating for this claim based on reviews
            overall_rating = self._determine_overall_rating(reviews)
            
            processed_claim = {
                'claim_text': claim_text,
                'claimant': claimant,
                'claim_date': claim_date,
                'reviews': reviews,
                'review_count': len(reviews),
                'overall_rating': overall_rating,
                'rating_category': self._categorize_rating(overall_rating)
            }
            
            processed_claims.append(processed_claim)
        
        return processed_claims
    
    def _categorize_rating(self, rating: str) -> str:
        """
        Categorize a textual rating into standard categories
        
        Args:
            rating: Textual rating from fact checker
            
        Returns:
            Standardized rating category
        """
        if not rating:
            return 'UNVERIFIED'
        
        rating_lower = rating.lower()
        
        for category, keywords in self.RATING_CATEGORIES.items():
            if any(keyword in rating_lower for keyword in keywords):
                return category
        
        return 'MIXED'
    
    def _determine_overall_rating(self, reviews: List[Dict]) -> str:
        """
        Determine overall rating from multiple reviews
        
        Args:
            reviews: List of review data
            
        Returns:
            Overall rating text
        """
        if not reviews:
            return 'No rating available'
        
        # If only one review, use its rating
        if len(reviews) == 1:
            return reviews[0]['rating']
        
        # Count rating categories
        category_counts = {}
        for review in reviews:
            category = review.get('rating_category', 'UNVERIFIED')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        # Return the most common category
        most_common = max(category_counts.items(), key=lambda x: x[1])
        return most_common[0].replace('_', ' ').title()
    
    def search_evidence(self, claim: str, max_results: int = 10) -> Dict:
        """
        Search for evidence supporting or contradicting a claim
        
        Args:
            claim: The claim to search evidence for
            max_results: Maximum number of results to return
            
        Returns:
            Structured evidence data
        """
        fact_checks = self.get_fact_checks(claim)
        claims = fact_checks.get('claims', [])[:max_results]
        
        supporting = []
        contradicting = []
        mixed = []
        
        for claim_data in claims:
            category = claim_data.get('rating_category', 'UNVERIFIED')
            
            if category in ['TRUE', 'MOSTLY_TRUE', 'VERIFIED']:
                supporting.append(claim_data)
            elif category in ['FALSE', 'MOSTLY_FALSE', 'FAKE', 'MISLEADING']:
                contradicting.append(claim_data)
            else:
                mixed.append(claim_data)
        
        return {
            'supporting': supporting,
            'contradicting': contradicting,
            'mixed': mixed,
            'summary': {
                'supporting_count': len(supporting),
                'contradicting_count': len(contradicting),
                'mixed_count': len(mixed),
                'total_count': len(claims)
            }
        }
    
    def get_claim_details(self, claim_text: str) -> Optional[Dict]:
        """
        Get detailed information about a specific claim
        
        Args:
            claim_text: The exact claim text to look up
            
        Returns:
            Detailed claim information or None if not found
        """
        result = self.get_fact_checks(claim_text)
        claims = result.get('claims', [])
        
        if not claims:
            return None
        
        # Return the first matching claim
        return claims[0]
