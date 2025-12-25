"""
Base scraper module that defines the interface for all scrapers.
"""
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    """Base class for all scrapers."""
    
    def __init__(self, source_config: Dict[str, Any]):
        """
        Initialize the scraper with source configuration.
        
        Args:
            source_config: Dictionary containing source configuration
        """
        self.name = source_config.get('name', 'Unknown Source')
        self.url = source_config.get('url', '')
        self.category = source_config.get('category', 'uncategorized')
        self.config = source_config
        logger.info(f"Initialized {self.__class__.__name__} for {self.name}")
    
    @abstractmethod
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape content from the source.
        
        Returns:
            List of dictionaries containing article data with keys:
                - title: Article title
                - url: URL to the article
                - content: Full text content of the article
                - date: Publication date
                - author: Author name(s)
                - source: Source name
        """
        pass
    
    def clean_content(self, content: str) -> str:
        """
        Clean the scraped content by removing unnecessary elements.
        
        Args:
            content: Raw content string
            
        Returns:
            Cleaned content string
        """
        # Basic cleaning - override in subclasses for specific cleaning logic
        if not content:
            return ""
        
        # Remove extra whitespace
        content = ' '.join(content.split())
        return content

    def _make_request(self, url: str) -> Optional[requests.Response]:
        headers = getattr(self, 'headers', {})
        timeout = getattr(self, 'timeout', 10)
        retries = getattr(self, 'retry_count', 3)

        for attempt in range(retries):
            try:
                resp = requests.get(url, headers=headers, timeout=timeout)
                resp.raise_for_status()
                return resp
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt+1}/{retries} failed for {url}: {str(e)}")
                if attempt == retries - 1:
                    logger.error(f"Failed to fetch content from {url} after {retries} attempts")
        return None

    def html_to_text(self, html: str) -> str:
        if not html:
            return ""

        soup = BeautifulSoup(html, 'html.parser')
        for element in soup.select('nav, header, footer, aside, .ads, .advertisement, .sidebar, script, style'):
            element.decompose()
        main_content = None
        for selector in ['article', '.post-content', '.entry-content', '.content', 'main', '#content', '.article-body']:
            main_content = soup.select_one(selector)
            if main_content:
                break

        text = (main_content.get_text() if main_content else (soup.body.get_text() if soup.body else soup.get_text()))
        return self.clean_content(text)
