"""
Anki flashcard generator for emergency medicine content.
"""
import logging
import os
import datetime
import genanki
from typing import Dict, Any, List

from emergency_med_scraper.config import ANKI
from emergency_med_scraper.utils.helpers import truncate_text

logger = logging.getLogger(__name__)

class AnkiGenerator:
    """Generator for Anki flashcards."""
    
    def __init__(self):
        """Initialize the Anki generator."""
        self.deck_name = ANKI.get('deck_name', 'Emergency Medicine')
        self.model_name = ANKI.get('model_name', 'Emergency Medicine Card')
        self.tags = ANKI.get('tags', ['emergency_medicine', 'auto_generated'])
        self.fields = ANKI.get('fields', {
            'front': 'Question',
            'back': 'Answer',
            'source': 'Source',
            'date': 'Date Added'
        })
        self.output_dir = ANKI.get('output_dir', 'anki_decks')
        self.cards_per_article = ANKI.get('flashcards_per_article', 3)
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Generate a unique model ID (should be consistent for the same model)
        self.model_id = self._generate_id(self.model_name)
        
        # Create the note model
        self.model = self._create_model()
        
        logger.info(f"Initialized AnkiGenerator with deck: {self.deck_name}")
    
    def _generate_id(self, name: str) -> int:
        """
        Generate a deterministic ID from a name.
        
        Args:
            name: Name to generate ID from
            
        Returns:
            Integer ID
        """
        # Use a hash of the name to create a consistent ID
        return abs(hash(name)) % (10 ** 10)
    
    def _create_model(self) -> genanki.Model:
        """
        Create the Anki note model.
        
        Returns:
            Anki note model
        """
        fields = [
            {'name': field_name} for field_name in self.fields.values()
        ]
        
        templates = [
            {
                'name': 'Card 1',
                'qfmt': '{{' + self.fields['front'] + '}}',
                'afmt': '{{FrontSide}}<hr id="answer">{{' + self.fields['back'] + '}}<br><br><small>Source: {{' + self.fields['source'] + '}}<br>Added: {{' + self.fields['date'] + '}}</small>',
            },
        ]
        
        return genanki.Model(
            self.model_id,
            self.model_name,
            fields=fields,
            templates=templates
        )
    
    def generate_flashcards(self, articles: List[Dict[str, Any]], answer_source: str = "summary") -> str:
        """
        Generate Anki flashcards from articles.
        
        Args:
            articles: List of article dictionaries
        
        Returns:
            Path to the generated Anki deck file
        """
        logger.info(f"Generating Anki flashcards for {len(articles)} articles")
        
        # Create a new deck
        deck_id = self._generate_id(self.deck_name + str(datetime.datetime.now().date()))
        deck = genanki.Deck(deck_id, self.deck_name)
        
        for article in articles:
            cards = self._generate_cards_for_article(article, answer_source=answer_source)
            for card in cards:
                note = genanki.Note(
                    model=self.model,
                    fields=[
                        card['question'],
                        card['answer'],
                        article.get('url', ''),
                        datetime.datetime.now().strftime('%Y-%m-%d')
                    ],
                    tags=self.tags + [article.get('category', 'uncategorized')]
                )
                deck.add_note(note)
        
        # Generate a filename with date
        date_str = datetime.datetime.now().strftime('%Y%m%d')
        filename = f"{self.deck_name.replace(' ', '_')}_{date_str}.apkg"
        filepath = os.path.join(self.output_dir, filename)
        
        # Save the deck
        genanki.Package(deck).write_to_file(filepath)
        logger.info(f"Saved Anki deck to {filepath}")
        
        return filepath
    
    def _generate_cards_for_article(self, article: Dict[str, Any], answer_source: str = "summary") -> List[Dict[str, str]]:
        """
        Generate flashcards for a single article from its content.
        
        Args:
            article: Article dictionary
        
        Returns:
            List of flashcard dictionaries with 'question' and 'answer' keys
        """
        cards = []
        title = article.get('title', 'Unknown Article')
        content = article.get('content', '')
        summary = article.get('summary', '')
        url = article.get('url', '')
        
        # Generate a question-answer pair based on the title
        question = f"What are the key points about {title}?"
        answer_text = (summary if answer_source == "summary" else content) or summary or content
        # Keep answers concise for main card
        answer = truncate_text(answer_text, max_length=600)
        cards.append({'question': question, 'answer': answer})
        
        # Optionally, add one extra detail card when content is long
        paragraphs = [p.strip() for p in content.split('\n') if len(p.strip().split()) > 5]
        if paragraphs:
            cards.append({
                'question': f"Detail from {title}:",
                'answer': truncate_text(paragraphs[0], max_length=800)
            })
        return cards
