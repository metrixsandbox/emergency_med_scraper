# Emergency Medicine Content Scraper and Anki Flashcard Generator

This application automatically scrapes emergency medicine blogs, journals, and articles, generates summaries of the content, and creates Anki flashcards for study purposes.

## Features

- Scrapes content from multiple emergency medicine sources
- Generates concise summaries of articles using NLP
- Creates Anki flashcards from the content
- Configurable sources and update frequency
- Easy to extend with new sources

## Setup

1. Clone this repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Configure your sources in `config.py`
4. Run the application:
   ```
   python -m emergency_med_scraper.main
   ```

## Requirements

- Python 3.8+
- Anki (for importing flashcards)

## Configuration

Edit `config.py` to add or modify sources, adjust scraping frequency, or customize the summarization parameters.

## License

MIT
