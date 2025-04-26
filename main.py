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
import datetime
import time
import schedule
from typing import Dict, List, Any
from pathlib import Path

# Set up logging before imports
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('scraper.log')
    ]
)
logger = logging.getLogger(__name__)

# Import project modules
from emergency_med_scraper.scrapers.scraper_factory import ScraperFactory
from emergency_med_scraper.summarizers.summarizer_factory import SummarizerFactory
from emergency_med_scraper.anki_integration.anki_generator import AnkiGenerator
from emergency_med_scraper.config import SCRAPE_SETTINGS, ANKI


class EmergencyMedScraper:
    """Main application class for the emergency medicine scraper."""
    
    def __init__(self):
        """Initialize the scraper application."""
        self.scrapers = ScraperFactory.create_all_scrapers()
        self.summarizer = SummarizerFactory.create_summarizer()
        self.anki_generator = AnkiGenerator()
        
        # Create output directory for Anki decks
        os.makedirs(ANKI['output_dir'], exist_ok=True)
        
        logger.info("Emergency Medicine Scraper initialized")
    
    def run(self):
        """Run the scraper once."""
        logger.info("Starting scraper run")
        
        # Step 1: Scrape articles from all sources
        articles = self._scrape_articles()
        
        if not articles:
            logger.warning("No articles found")
            return
        
        # Step 2: Generate summaries for all articles
        summaries = self._generate_summaries(articles)
        
        # Step 3: Generate Anki flashcards
        deck_path = self._generate_flashcards(articles, summaries)
        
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
        
        logger.info(f"Total articles scraped: {len(all_articles)}")
        return all_articles
    
    def _generate_summaries(self, articles: List[Dict[str, Any]]) -> Dict[str, str]:
        """Generate summaries for all articles."""
        summaries = {}
        
        for article in articles:
            try:
                url = article.get('url', '')
                title = article.get('title', 'Untitled')
                content = article.get('content', '')
                
                logger.info(f"Generating summary for: {title}")
                summary = self.summarizer.summarize(content, title)
                
                summaries[url] = summary
                logger.debug(f"Summary generated for {title}: {summary[:100]}...")
            except Exception as e:
                logger.error(f"Error generating summary for {article.get('title', 'Unknown')}: {str(e)}")
        
        logger.info(f"Generated {len(summaries)} summaries")

        # Save summaries as JSON for web app access
        import os, json
        summaries_dir = os.path.join(os.path.dirname(__file__), 'summaries')
        os.makedirs(summaries_dir, exist_ok=True)
        summaries_path = os.path.join(summaries_dir, 'latest_summaries.json')
        try:
            with open(summaries_path, 'w', encoding='utf-8') as f:
                json.dump(summaries, f, ensure_ascii=False, indent=2)
            logger.info(f"Summaries saved to {summaries_path}")
        except Exception as e:
            logger.error(f"Error saving summaries to JSON: {str(e)}")

        return summaries
    
    def _generate_flashcards(self, articles: List[Dict[str, Any]], summaries: Dict[str, str]) -> str:
        """Generate Anki flashcards from articles and summaries."""
        try:
            logger.info("Generating Anki flashcards")
            deck_path = self.anki_generator.generate_flashcards(articles, summaries)
            return deck_path
        except Exception as e:
            logger.error(f"Error generating Anki flashcards: {str(e)}")
            return ""


def schedule_runs():
    """Schedule regular runs of the scraper."""
    scraper = EmergencyMedScraper()
    
    # Run immediately
    scraper.run()
    
    # Schedule future runs
    frequency_hours = SCRAPE_SETTINGS.get('frequency', 24)
    schedule.every(frequency_hours).hours.do(scraper.run)
    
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
    
    args = parser.parse_args()
    
    # Set debug logging if requested
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        if args.run_once:
            # Run once and exit
            scraper = EmergencyMedScraper()
            deck_path = scraper.run()
            if deck_path:
                print(f"\nAnki deck generated: {deck_path}")
        else:
            # Run on schedule
            schedule_runs()
    except KeyboardInterrupt:
        logger.info("Scraper stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unhandled exception: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()