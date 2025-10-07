from typing import Dict, Any, List, Optional
import asyncio
import aiohttp
from bs4 import BeautifulSoup
import re
import logging
from urllib.parse import quote, urljoin
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FactCheckProcessor:
    """
    Handles fact-checking of text using multiple online sources
    """
    
    def __init__(self):
        """
        Initialize the fact-check processor with source configurations
        """
        # Google Fact Check API configuration
        self.google_factcheck_api_key = os.getenv('GOOGLE_FACTCHECK_API_KEY') or os.getenv('GEMINI_API_KEY')
        self.google_factcheck_base_url = "https://factchecktools.googleapis.com/v1alpha1"
        
        # Tavily API configuration
        self.tavily_api_key = os.getenv('TAVILY_API_KEY')
        self.tavily_base_url = "https://api.tavily.com"
        
        self.sources = {
            'snopes': {
                'base_url': 'https://www.snopes.com',
                'search_url': 'https://www.snopes.com/search/',
                'search_param': 'q',
                'article_selector': 'article, .search-result, .fact-check-item',
                'title_selector': 'h1, h2, h3, .title, .headline',
                'link_selector': 'a',
                'verdict_keywords': {
                    'true': ['true', 'verified', 'correct', 'accurate'],
                    'false': ['false', 'fake', 'misleading', 'incorrect', 'debunked'],
                    'unverified': ['unverified', 'unproven', 'mixed', 'partially']
                }
            },
            'factcheck': {
                'base_url': 'https://www.factcheck.org',
                'search_url': 'https://www.factcheck.org/search/',
                'search_param': 's',
                'article_selector': 'article, .post, .search-result',
                'title_selector': 'h1, h2, h3, .entry-title',
                'link_selector': 'a',
                'verdict_keywords': {
                    'true': ['true', 'accurate', 'correct'],
                    'false': ['false', 'misleading', 'incorrect'],
                    'unverified': ['unclear', 'mixed', 'partially']
                }
            },
            'hoax_slayer': {
                'base_url': 'https://www.hoax-slayer.net',
                'search_url': 'https://www.hoax-slayer.net/search/',
                'search_param': 'q',
                'article_selector': 'article, .post, .search-result',
                'title_selector': 'h1, h2, h3, .entry-title',
                'link_selector': 'a',
                'verdict_keywords': {
                    'true': ['true', 'real', 'legitimate'],
                    'false': ['false', 'hoax', 'fake', 'scam'],
                    'unverified': ['unclear', 'mixed']
                }
            }
        }
        
        self.timeout = aiohttp.ClientTimeout(total=30)
    
    async def process(self, text: str) -> Dict[str, Any]:
        """
        Process text for fact-checking across multiple sources
        
        Args:
            text: Text to fact-check
            
        Returns:
            Dict containing fact-check results
        """
        try:
            # Extract key phrases for searching
            search_phrases = self._extract_search_phrases(text)
            
            # Search across all sources (including Google Fact Check API)
            results = await self._search_all_sources(search_phrases)
            
            # Search Google Fact Check API if API key is available
            google_results = []
            if self.google_factcheck_api_key:
                try:
                    google_results = await self._search_google_factcheck(text)
                    results.extend(google_results)
                except Exception as e:
                    logger.warning(f"Google Fact Check API search failed: {e}")
            
            # Search Tavily API if API key is available
            tavily_results = []
            if self.tavily_api_key:
                try:
                    tavily_results = await self._search_tavily(text)
                    results.extend(tavily_results)
                except Exception as e:
                    logger.warning(f"Tavily API search failed: {e}")
            
            # Analyze results and determine verdict
            verdict = self._determine_overall_verdict(results)
            
            sources_searched = list(self.sources.keys())
            if self.google_factcheck_api_key:
                sources_searched.append('google_factcheck')
            if self.tavily_api_key:
                sources_searched.append('tavily')
            
            return {
                "input_text": text,
                "verdict": verdict,
                "evidence_links": [result['url'] for result in results if result['url']],
                "search_phrases": search_phrases,
                "sources_searched": sources_searched,
                "total_results": len(results),
                "google_factcheck_results": len(google_results) if google_results else 0,
                "tavily_results": len(tavily_results) if tavily_results else 0
            }
            
        except Exception as e:
            logger.error(f"Error in fact-checking: {str(e)}")
            return {
                "input_text": text,
                "verdict": "Error occurred",
                "evidence_links": [],
                "error": str(e)
            }
    
    def _extract_search_phrases(self, text: str) -> List[str]:
        """
        Extract key phrases from text for searching
        
        Args:
            text: Input text
            
        Returns:
            List of search phrases
        """
        # Clean and split text
        cleaned_text = re.sub(r'[^\w\s]', ' ', text.lower())
        words = cleaned_text.split()
        
        # Extract phrases of different lengths
        phrases = []
        
        # Single important words (longer than 4 characters)
        important_words = [word for word in words if len(word) > 4]
        phrases.extend(important_words[:5])  # Limit to 5 most important words
        
        # Two-word phrases
        for i in range(len(words) - 1):
            phrase = f"{words[i]} {words[i+1]}"
            if len(phrase) > 8:  # Only meaningful phrases
                phrases.append(phrase)
        
        # Three-word phrases (for specific claims)
        for i in range(len(words) - 2):
            phrase = f"{words[i]} {words[i+1]} {words[i+2]}"
            if len(phrase) > 12:
                phrases.append(phrase)
        
        # Remove duplicates and limit results
        unique_phrases = list(dict.fromkeys(phrases))[:10]
        
        return unique_phrases
    
    async def _search_all_sources(self, search_phrases: List[str]) -> List[Dict[str, Any]]:
        """
        Search all fact-check sources for the given phrases
        
        Args:
            search_phrases: List of phrases to search for
            
        Returns:
            List of search results from all sources
        """
        all_results = []
        
        # Create tasks for concurrent searching
        tasks = []
        for source_name, source_config in self.sources.items():
            for phrase in search_phrases[:3]:  # Limit to 3 phrases per source
                task = self._search_source(source_name, source_config, phrase)
                tasks.append(task)
        
        # Execute all searches concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Search error: {result}")
                continue
            
            if result and isinstance(result, list):
                all_results.extend(result)
        
        # Remove duplicates and sort by relevance
        unique_results = self._deduplicate_results(all_results)
        
        return unique_results[:10]  # Return top 10 results
    
    async def _search_source(self, source_name: str, source_config: Dict, phrase: str) -> List[Dict[str, Any]]:
        """
        Search a specific source for a phrase
        
        Args:
            source_name: Name of the source
            source_config: Configuration for the source
            phrase: Search phrase
            
        Returns:
            List of search results
        """
        try:
            # Construct search URL
            search_url = f"{source_config['search_url']}?{source_config['search_param']}={quote(phrase)}"
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(search_url) as response:
                    if response.status != 200:
                        logger.warning(f"Failed to search {source_name}: HTTP {response.status}")
                        return []
                    
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Find articles/results
                    articles = soup.select(source_config['article_selector'])
                    
                    results = []
                    for article in articles[:5]:  # Limit to 5 results per search
                        result = self._extract_article_info(article, source_config, source_name)
                        if result:
                            results.append(result)
                    
                    return results
                    
        except Exception as e:
            logger.error(f"Error searching {source_name}: {str(e)}")
            return []
    
    def _extract_article_info(self, article_element, source_config: Dict, source_name: str) -> Optional[Dict[str, Any]]:
        """
        Extract information from an article element
        
        Args:
            article_element: BeautifulSoup element
            source_config: Source configuration
            source_name: Name of the source
            
        Returns:
            Article information dict or None
        """
        try:
            # Extract title
            title_elem = article_element.select_one(source_config['title_selector'])
            title = title_elem.get_text(strip=True) if title_elem else ""
            
            # Extract link
            link_elem = article_element.select_one(source_config['link_selector'])
            if not link_elem:
                return None
            
            href = link_elem.get('href', '')
            if not href:
                return None
            
            # Make absolute URL
            url = urljoin(source_config['base_url'], href)
            
            # Extract snippet/preview
            snippet = article_element.get_text(strip=True)[:200] + "..."
            
            # Determine verdict from content
            verdict = self._determine_verdict(snippet, source_config['verdict_keywords'])
            
            return {
                'title': title,
                'url': url,
                'snippet': snippet,
                'verdict': verdict,
                'source': source_name
            }
            
        except Exception as e:
            logger.error(f"Error extracting article info: {str(e)}")
            return None
    
    def _determine_verdict(self, text: str, verdict_keywords: Dict[str, List[str]]) -> str:
        """
        Determine verdict from text content
        
        Args:
            text: Text content
            verdict_keywords: Keywords for different verdicts
            
        Returns:
            Verdict string
        """
        text_lower = text.lower()
        
        # Count keyword matches
        true_count = sum(1 for keyword in verdict_keywords['true'] if keyword in text_lower)
        false_count = sum(1 for keyword in verdict_keywords['false'] if keyword in text_lower)
        unverified_count = sum(1 for keyword in verdict_keywords['unverified'] if keyword in text_lower)
        
        # Determine verdict based on counts
        if false_count > true_count and false_count > unverified_count:
            return "Likely False"
        elif true_count > false_count and true_count > unverified_count:
            return "Likely True"
        elif unverified_count > 0:
            return "Unverified"
        else:
            return "No verdict found"
    
    def _deduplicate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate results based on URL
        
        Args:
            results: List of results
            
        Returns:
            Deduplicated list
        """
        seen_urls = set()
        unique_results = []
        
        for result in results:
            url = result.get('url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)
        
        return unique_results
    
    def _determine_overall_verdict(self, results: List[Dict[str, Any]]) -> str:
        """
        Determine overall verdict from all results
        
        Args:
            results: List of search results
            
        Returns:
            Overall verdict string
        """
        if not results:
            return "No evidence found"
        
        # Count verdicts from individual results
        verdict_counts = {
            "Likely True": 0,
            "Likely False": 0,
            "Unverified": 0,
            "No verdict found": 0
        }
        
        for result in results:
            verdict = result.get('verdict', 'No verdict found')
            if verdict in verdict_counts:
                verdict_counts[verdict] += 1
        
        # Determine overall verdict based on majority
        max_count = max(verdict_counts.values())
        if max_count == 0:
            return "No evidence found"
        
        # Find verdict with highest count
        for verdict, count in verdict_counts.items():
            if count == max_count:
                return verdict
        
        return "Unverified"
    
    async def _search_google_factcheck(self, text: str) -> List[Dict[str, Any]]:
        """
        Search Google Fact Check API for claims
        
        Args:
            text: Text to search for
            
        Returns:
            List of fact-check results from Google
        """
        if not self.google_factcheck_api_key:
            return []
        
        try:
            # Use the first few words as query for Google Fact Check API
            query = ' '.join(text.split()[:10])  # Use first 10 words
            
            url = f"{self.google_factcheck_base_url}/claims:search"
            params = {
                'query': query,
                'key': self.google_factcheck_api_key,
                'pageSize': 10,
                'languageCode': 'en'
            }
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []
                        
                        for claim in data.get('claims', []):
                            # Extract claim information
                            claim_text = claim.get('text', '')
                            claim_date = claim.get('claimDate', '')
                            claim_review = claim.get('claimReview', [])
                            
                            # Get the most recent review if available
                            if claim_review:
                                review = claim_review[0]  # Get first review
                                publisher = review.get('publisher', {})
                                review_url = review.get('url', '')
                                review_title = review.get('title', '')
                                
                                # Map Google's verdict to our format
                                verdict_map = {
                                    'FALSE': 'Likely False',
                                    'TRUE': 'Likely True',
                                    'PARTIALLY_TRUE': 'Unverified',
                                    'UNVERIFIED': 'Unverified'
                                }
                                
                                review_verdict = review.get('textualRating', 'UNVERIFIED')
                                verdict = verdict_map.get(review_verdict.upper(), 'Unverified')
                                
                                results.append({
                                    'title': review_title or claim_text,
                                    'url': review_url,
                                    'source': publisher.get('name', 'Google Fact Check'),
                                    'verdict': verdict,
                                    'date': claim_date,
                                    'claim_text': claim_text[:200] + '...' if len(claim_text) > 200 else claim_text
                                })
                        
                        logger.info(f"Google Fact Check API found {len(results)} results")
                        return results
                    
                    else:
                        logger.warning(f"Google Fact Check API returned status {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error searching Google Fact Check API: {e}")
            return []
    
    async def _search_tavily(self, text: str) -> List[Dict[str, Any]]:
        """
        Search Tavily API for fact-checking information
        
        Args:
            text: Text to search for
            
        Returns:
            List of search results from Tavily
        """
        if not self.tavily_api_key:
            return []
        
        try:
            # Use the first few words as query for Tavily
            query = ' '.join(text.split()[:10])  # Use first 10 words
            
            url = f"{self.tavily_base_url}/search"
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {self.tavily_api_key}'
            }
            
            payload = {
                'query': query,
                'search_depth': 'basic',
                'include_answer': True,
                'include_images': False,
                'include_raw_content': False,
                'max_results': 5,
                'include_domains': [],
                'exclude_domains': []
            }
            
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.post(url, headers=headers, json=payload) as response:
                    if response.status == 200:
                        data = await response.json()
                        results = []
                        
                        # Process search results
                        for result in data.get('results', []):
                            title = result.get('title', '')
                            url_link = result.get('url', '')
                            content = result.get('content', '')
                            score = result.get('score', 0)
                            
                            # Determine verdict based on content analysis
                            verdict = self._analyze_tavily_content(content)
                            
                            results.append({
                                'title': title,
                                'url': url_link,
                                'source': 'Tavily Search',
                                'verdict': verdict,
                                'content': content[:200] + '...' if len(content) > 200 else content,
                                'relevance_score': score
                            })
                        
                        logger.info(f"Tavily API found {len(results)} results")
                        return results
                    
                    else:
                        logger.warning(f"Tavily API returned status {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error searching Tavily API: {e}")
            return []
    
    def _analyze_tavily_content(self, content: str) -> str:
        """
        Analyze Tavily content to determine fact-check verdict
        
        Args:
            content: Content from Tavily search result
            
        Returns:
            Verdict string
        """
        content_lower = content.lower()
        
        # Keywords that suggest the claim is false or misleading
        false_keywords = ['false', 'fake', 'misleading', 'incorrect', 'debunked', 'hoax', 'scam']
        # Keywords that suggest the claim is true
        true_keywords = ['true', 'verified', 'accurate', 'correct', 'confirmed', 'legitimate']
        
        false_count = sum(1 for keyword in false_keywords if keyword in content_lower)
        true_count = sum(1 for keyword in true_keywords if keyword in content_lower)
        
        if false_count > true_count:
            return 'Likely False'
        elif true_count > false_count:
            return 'Likely True'
        else:
            return 'Unverified'
