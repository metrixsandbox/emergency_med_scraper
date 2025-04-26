"""
Base scraper module that defines the interface for all scrapers.
"""
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Any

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
