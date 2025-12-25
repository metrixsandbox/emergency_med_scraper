#!/usr/bin/env python3
"""
Emergency Medicine Content Scraper and Anki Flashcard Generator

This application scrapes emergency medicine blogs, journals, and articles,
generates summaries, and creates Anki flashcards for study purposes.
"""
import os
import sys
import logging
import argparse
import time
import schedule
from typing import Dict, List, Any

# Import project modules
from emergency_med_scraper.scrapers.scraper_factory import ScraperFactory
from emergency_med_scraper.anki_integration.anki_generator import AnkiGenerator
from emergency_med_scraper.config import SCRAPE_SETTINGS, ANKI, LOGGING
_level = getattr(logging, str(LOGGING.get('level', 'INFO')).upper(), logging.INFO)
_fmt = LOGGING.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')

root_logger = logging.getLogger()
root_logger.setLevel(_level)
root_logger.handlers = []

_stream = logging.StreamHandler()
_stream.setFormatter(logging.Formatter(_fmt))
root_logger.addHandler(_stream)

_file = logging.FileHandler(LOGGING.get('file', 'scraper.log'))
_file.setFormatter(logging.Formatter(_fmt))
root_logger.addHandler(_file)

logger = logging.getLogger(__name__)


class EmergencyMedScraper:
    """Main application class for the emergency medicine scraper."""
    
    def __init__(self):
        """Initialize the scraper application."""
        self.scrapers = ScraperFactory.create_all_scrapers()
        self.anki_generator = AnkiGenerator()
        
        # Create output directory for Anki decks
        os.makedirs(ANKI['output_dir'], exist_ok=True)
        
        logger.info("Emergency Medicine Scraper initialized")
    
    def run(self, answer_source: str = "summary"):
        """Run the scraper once."""
        logger.info("Starting scraper run")
        
        # Step 1: Scrape articles from all sources
        articles = self._scrape_articles()
        
        # Step 2: Generate Anki flashcards directly from articles
        deck_path = self._generate_flashcards(articles, answer_source=answer_source)
        
        logger.info(f"Scraper run completed. Anki deck saved to: {deck_path}")
        return deck_path
    
    def _scrape_articles(self) -> List[Dict[str, Any]]:
        """Scrape articles from all sources."""
        all_articles = []
        
        for scraper in self.scrapers:
            try:
                logger.info(f"Scraping with {scraper.__class__.__name__} for {scraper.name}")
                articles = scraper.scrape()
                logger.info(f"Found {len(articles)} articles from {scraper.name}")
                all_articles.extend(articles)
            except Exception as e:
                logger.error(f"Error scraping {scraper.name}: {str(e)}")
        
        # Deduplicate by URL
        seen_urls = set()
        unique_articles: List[Dict[str, Any]] = []
        for art in all_articles:
            url = art.get('url') or ''
            if url and url in seen_urls:
                continue
            seen_urls.add(url)
            unique_articles.append(art)

        logger.info(f"Total unique articles scraped: {len(unique_articles)}")
        
        # Save articles as JSON for web app access
        import os, json
        summaries_dir = os.path.join(os.path.dirname(__file__), 'summaries')
        os.makedirs(summaries_dir, exist_ok=True)
        articles_path = os.path.join(summaries_dir, 'latest_articles.json')
        try:
            with open(articles_path, 'w', encoding='utf-8') as f:
                json.dump(unique_articles, f, ensure_ascii=False, indent=2)
            logger.info(f"Articles saved to {articles_path}")
        except Exception as e:
            logger.error(f"Error saving articles to JSON: {str(e)}")
        
        return unique_articles
    
    def _generate_flashcards(self, articles: List[Dict[str, Any]], answer_source: str = "summary") -> str:
        """Generate Anki flashcards from articles."""
        try:
            logger.info("Generating Anki flashcards")
            deck_path = self.anki_generator.generate_flashcards(articles, answer_source=answer_source)
            return deck_path
        except Exception as e:
            logger.error(f"Error generating Anki flashcards: {str(e)}")
            return ""


def schedule_runs(answer_source: str = "summary"):
    """Schedule regular runs of the scraper."""
    scraper = EmergencyMedScraper()
    
    # Run immediately
    scraper.run(answer_source=answer_source)
    
    # Schedule future runs
    frequency_hours = SCRAPE_SETTINGS.get('frequency', 24)
    schedule.every(frequency_hours).hours.do(scraper.run, answer_source=answer_source)
    
    logger.info(f"Scheduled scraper to run every {frequency_hours} hours")
    
    # Keep the script running
    while True:
        schedule.run_pending()
        time.sleep(60)


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(description="Emergency Medicine Content Scraper and Anki Flashcard Generator")
    parser.add_argument(
        "--run-once", 
        action="store_true", 
        help="Run the scraper once and exit"
    )
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Enable debug logging"
    )
    parser.add_argument(
        "--answer-source",
        choices=["summary", "content"],
        default="summary",
        help="Choose which field to use for Anki answers (summary or full content)"
    )
    
    args = parser.parse_args()
    
    # Set debug logging if requested
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        if args.run_once:
            # Run once and exit
            scraper = EmergencyMedScraper()
            deck_path = scraper.run(answer_source=args.answer_source)
            if deck_path:
                print(f"\nAnki deck generated: {deck_path}")
        else:
            # Run on schedule
            schedule_runs(answer_source=args.answer_source)
    except KeyboardInterrupt:
        logger.info("Scraper stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unhandled exception: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()