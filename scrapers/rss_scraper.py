"""
RSS feed scraper for emergency medicine content.
"""
import logging
import datetime
import feedparser
from typing import Dict, List, Any

from emergency_med_scraper.scrapers.base_scraper import BaseScraper
from emergency_med_scraper.config import SCRAPE_SETTINGS

logger = logging.getLogger(__name__)

class RSSFeedScraper(BaseScraper):
    """Scraper for RSS feeds."""
    
    def __init__(self, source_config: Dict[str, Any]):
        """Initialize the RSS feed scraper."""
        super().__init__(source_config)
        self.headers = {
            'User-Agent': SCRAPE_SETTINGS['user_agent']
        }
        self.timeout = SCRAPE_SETTINGS['timeout']
        self.retry_count = SCRAPE_SETTINGS['retry_count']
        self.max_articles = SCRAPE_SETTINGS['max_articles_per_source']
    
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape articles from an RSS feed.
        
        Returns:
            List of article dictionaries
        """
        logger.info(f"Scraping RSS feed: {self.name} ({self.url})")
        articles = []
        
        try:
            feed = feedparser.parse(self.url)
            
            if not feed.entries:
                logger.warning(f"No entries found in feed: {self.name}")
                return articles
            
            # Process each entry in the feed
            for entry in feed.entries[:self.max_articles]:
                try:
                    article = self._process_entry(entry)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.error(f"Error processing entry in {self.name}: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(articles)} articles from {self.name}")
            return articles
            
        except Exception as e:
            logger.error(f"Error scraping RSS feed {self.name}: {str(e)}")
            return articles
    
    def _process_entry(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a single RSS feed entry.
        
        Args:
            entry: RSS feed entry
            
        Returns:
            Article dictionary
        """
        # Extract basic metadata
        title = entry.get('title', 'Untitled')
        url = entry.get('link', '')
        
        # Extract date
        published = entry.get('published_parsed') or entry.get('updated_parsed')
        if published:
            date = datetime.datetime(*published[:6])
        else:
            date = datetime.datetime.now()
        
        # Extract author
        author = entry.get('author', 'Unknown')
        
        # Extract content and preview
        preview = ""
        content = ""
        if 'content' in entry and entry.content:
            for content_item in entry.content:
                if 'value' in content_item:
                    content += content_item.value
        if not content and 'summary' in entry:
            preview = entry.summary
        
        # Normalize HTML to text
        if content:
            content = self.html_to_text(content)
        if preview:
            preview = self.html_to_text(preview)
        
        # If content is still empty or too short, fetch the full article
        if not content or len(content.split()) < 50:
            content = self._fetch_full_content(url)
        
        # Build a short summary from preview or content
        summary_text = preview or content
        if summary_text:
            words = summary_text.split()
            summary_text = ' '.join(words[:80])
        
        # Clean the content
        content = self.clean_content(content)
        
        return {
            'title': title,
            'url': url,
            'content': content,
            'date': date,
            'author': author,
            'source': self.name,
            'category': self.category,
            'summary': summary_text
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
        return self.html_to_text(response.text)
