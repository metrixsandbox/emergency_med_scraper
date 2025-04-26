"""
RSS feed scraper for emergency medicine content.
"""
import logging
import datetime
import feedparser
import requests
from typing import Dict, List, Any
from bs4 import BeautifulSoup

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
        
        # Extract content
        content = ""
        if 'content' in entry and entry.content:
            for content_item in entry.content:
                if 'value' in content_item:
                    content += content_item.value
        elif 'summary' in entry:
            content = entry.summary
        
        # If content is HTML, parse it
        if content and ('<' in content and '>' in content):
            soup = BeautifulSoup(content, 'html.parser')
            content = soup.get_text()
        
        # If content is still empty or too short, fetch the full article
        if not content or len(content.split()) < 50:
            content = self._fetch_full_content(url)
        
        # Clean the content
        content = self.clean_content(content)
        
        return {
            'title': title,
            'url': url,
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
        
        for attempt in range(self.retry_count):
            try:
                response = requests.get(url, headers=self.headers, timeout=self.timeout)
                response.raise_for_status()
                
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
                
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt+1}/{self.retry_count} failed for {url}: {str(e)}")
                if attempt == self.retry_count - 1:
                    logger.error(f"Failed to fetch content from {url} after {self.retry_count} attempts")
                    return ""
        
        return ""
