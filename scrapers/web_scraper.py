"""
Web scraper for emergency medicine content.
"""
import logging
import datetime
import requests
from typing import Dict, List, Any
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from emergency_med_scraper.scrapers.base_scraper import BaseScraper
from emergency_med_scraper.config import SCRAPE_SETTINGS

logger = logging.getLogger(__name__)

class WebScraper(BaseScraper):
    """Scraper for web pages."""
    
    def __init__(self, source_config: Dict[str, Any]):
        """Initialize the web scraper."""
        super().__init__(source_config)
        self.selector = source_config.get('selector', 'article')
        self.headers = {
            'User-Agent': SCRAPE_SETTINGS['user_agent']
        }
        self.timeout = SCRAPE_SETTINGS['timeout']
        self.retry_count = SCRAPE_SETTINGS['retry_count']
        self.max_articles = SCRAPE_SETTINGS['max_articles_per_source']
    
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape articles from a web page.
        
        Returns:
            List of article dictionaries
        """
        logger.info(f"Scraping web page: {self.name} ({self.url})")
        articles = []
        
        try:
            response = self._make_request(self.url)
            if not response:
                return articles
            
            soup = BeautifulSoup(response.text, 'html.parser')
            article_elements = soup.select(self.selector)
            
            if not article_elements:
                logger.warning(f"No elements found with selector '{self.selector}' on {self.name}")
                return articles
            
            # Process each article element
            for element in article_elements[:self.max_articles]:
                try:
                    article = self._process_element(element)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.error(f"Error processing element in {self.name}: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(articles)} articles from {self.name}")
            return articles
            
        except Exception as e:
            logger.error(f"Error scraping web page {self.name}: {str(e)}")
            return articles
    
    def _make_request(self, url: str) -> requests.Response:
        """
        Make an HTTP request with retries.
        
        Args:
            url: URL to request
            
        Returns:
            Response object or None if failed
        """
        for attempt in range(self.retry_count):
            try:
                response = requests.get(url, headers=self.headers, timeout=self.timeout)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt+1}/{self.retry_count} failed for {url}: {str(e)}")
                if attempt == self.retry_count - 1:
                    logger.error(f"Failed to fetch content from {url} after {self.retry_count} attempts")
                    return None
        
        return None
    
    def _process_element(self, element: BeautifulSoup) -> Dict[str, Any]:
        """
        Process a single article element.
        
        Args:
            element: BeautifulSoup element representing an article
            
        Returns:
            Article dictionary
        """
        # Extract title and link
        title_element = element.select_one('h1, h2, h3, .title, .entry-title')
        title = title_element.get_text().strip() if title_element else 'Untitled'
        
        link_element = element.select_one('a') or title_element.find('a') if title_element else None
        article_url = link_element.get('href') if link_element else ''
        
        # Make sure URL is absolute
        if article_url and not article_url.startswith(('http://', 'https://')):
            article_url = urljoin(self.url, article_url)
        
        # Extract date
        date_element = element.select_one('.date, .published, time, .meta-date, .entry-date')
        date_str = date_element.get('datetime') if date_element and date_element.get('datetime') else date_element.get_text() if date_element else ''
        
        try:
            # Try to parse the date string (this is a simplified approach)
            date = datetime.datetime.strptime(date_str, '%Y-%m-%d')
        except (ValueError, TypeError):
            # If date parsing fails, use current date
            date = datetime.datetime.now()
        
        # Extract author
        author_element = element.select_one('.author, .byline, .meta-author')
        author = author_element.get_text().strip() if author_element else 'Unknown'
        
        # Extract preview content
        content_preview = ""
        content_element = element.select_one('.excerpt, .summary, .entry-summary, .content, p')
        if content_element:
            content_preview = content_element.get_text().strip()
        
        # Fetch full content if we have a URL
        content = ""
        if article_url:
            content = self._fetch_full_content(article_url)
        
        # Use preview content if full content fetch failed
        if not content and content_preview:
            content = content_preview
        
        # Clean the content
        content = self.clean_content(content)
        
        return {
            'title': title,
            'url': article_url,
            'content': content,
            'date': date,
            'author': author,
            'source': self.name,
            'category': self.category
        }
    
    def _fetch_full_content(self, url: str) -> str:
        """
        Fetch the full content of an article from its URL.
        
        Args:
            url: URL of the article
            
        Returns:
            Article content as text
        """
        if not url:
            return ""
        
        logger.info(f"Fetching full content from: {url}")
        
        response = self._make_request(url)
        if not response:
            return ""
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove navigation, headers, footers, ads, etc.
        for element in soup.select('nav, header, footer, aside, .ads, .advertisement, .sidebar, script, style'):
            element.decompose()
        
        # Try to find the main content
        main_content = None
        for selector in ['article', '.post-content', '.entry-content', '.content', 'main', '#content', '.article-body']:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if main_content:
            return main_content.get_text()
        else:
            # Fallback to body if no main content found
            return soup.body.get_text() if soup.body else ""
