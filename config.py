# Emergency Medicine Scraper Configuration

# Sources to scrape
SOURCES = {
    # RSS feeds
    'rss': [
        {
            'name': 'Life in the Fast Lane',
            'url': 'https://litfl.com/feed/',
            'category': 'blog'
        },
        {
            'name': 'EMCrit',
            'url': 'https://emcrit.org/feed/',
            'category': 'blog'
        },
        {
            'name': 'Academic Emergency Medicine',
            'url': 'https://onlinelibrary.wiley.com/feed/15532712/most-recent',
            'category': 'journal'
        },
        {
            'name': 'Annals of Emergency Medicine',
            'url': 'https://www.annemergmed.com/current.rss',
            'category': 'journal'
        },
        {
            'name': 'AliEM',
            'url': 'http://aliem.com/?feed=rss2',
            'category': 'journal'
        }
    ],
    
    # Direct web scraping
    'web': [
        {
            'name': 'REBEL EM',
            'url': 'https://rebelem.com/',
            'category': 'blog',
            'selector': 'article.post'
        }
    ]
}

# Scraping settings
SCRAPE_SETTINGS = {
    'frequency': 24,  # hours between scrapes
    'max_articles_per_source': 5,  # maximum number of articles to process per source per run
    'user_agent': 'Emergency Medicine Scraper Bot/1.0',
    'timeout': 10,  # seconds
    'retry_count': 3
}

# Summarization settings
SUMMARIZATION = {
    'method': 'transformers',  # 'nltk' or 'transformers'
    'model': 'facebook/bart-large-cnn',  # for transformers method
    'max_length': 150,  # maximum length of summary in words
    'min_length': 50,   # minimum length of summary in words
}

# Anki settings
ANKI = {
    'deck_name': 'Emergency Medicine',
    'model_name': 'Emergency Medicine Card',
    'tags': ['emergency_medicine', 'auto_generated'],
    'fields': {
        'front': 'Question',
        'back': 'Answer',
        'source': 'Source',
        'date': 'Date Added'
    },
    'output_dir': 'anki_decks',  # directory to save generated .apkg files
    'flashcards_per_article': 3,  # number of flashcards to generate per article
}

# Logging settings
LOGGING = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'file': 'scraper.log',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
}