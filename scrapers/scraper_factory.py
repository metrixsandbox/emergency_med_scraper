"""
Factory for creating scrapers based on source type.
"""
import logging
from typing import Dict, Any, List

from emergency_med_scraper.scrapers.base_scraper import BaseScraper
from emergency_med_scraper.scrapers.rss_scraper import RSSFeedScraper
from emergency_med_scraper.scrapers.web_scraper import WebScraper
from emergency_med_scraper.config import SOURCES

logger = logging.getLogger(__name__)

class ScraperFactory:
    """Factory for creating scrapers."""
    
    @staticmethod
    def create_scraper(source_type: str, source_config: Dict[str, Any]) -> BaseScraper:
        """
        Create a scraper based on source type.
        
        Args:
            source_type: Type of source ('rss' or 'web')
            source_config: Configuration for the source
            
        Returns:
            Appropriate scraper instance
            
        Raises:
            ValueError: If source type is not supported
        """
        if source_type == 'rss':
            return RSSFeedScraper(source_config)
        elif source_type == 'web':
            return WebScraper(source_config)
        else:
            raise ValueError(f"Unsupported source type: {source_type}")
    
    @staticmethod
    def create_all_scrapers() -> List[BaseScraper]:
        """
        Create scrapers for all configured sources.
        
        Returns:
            List of scraper instances
        """
        scrapers = []
        
        for source_type, sources in SOURCES.items():
            for source_config in sources:
                try:
                    scraper = ScraperFactory.create_scraper(source_type, source_config)
                    scrapers.append(scraper)
                except Exception as e:
                    logger.error(f"Error creating scraper for {source_config.get('name', 'Unknown')}: {str(e)}")
        
        logger.info(f"Created {len(scrapers)} scrapers")
        return scrapers
