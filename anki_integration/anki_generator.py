"""
Anki flashcard generator for emergency medicine content.
"""
import logging
import os
import datetime
import re
import genanki
import random
from typing import Dict, Any, List

from emergency_med_scraper.config import ANKI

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
    
    def generate_flashcards(self, articles: List[Dict[str, Any]], summaries: Dict[str, str]) -> str:
        """
        Generate Anki flashcards from articles and their summaries.
        
        Args:
            articles: List of article dictionaries
            summaries: Dictionary mapping article URLs to their summaries
            
        Returns:
            Path to the generated Anki deck file
        """
        logger.info(f"Generating Anki flashcards for {len(articles)} articles")
        
        # Create a new deck
        deck_id = self._generate_id(self.deck_name + str(datetime.datetime.now().date()))
        deck = genanki.Deck(deck_id, self.deck_name)
        
        # Add notes to the deck
        for article in articles:
            url = article.get('url', '')
            summary = summaries.get(url, '')
            
            if not summary:
                logger.warning(f"No summary found for article: {article.get('title', 'Unknown')}")
                continue
            
            # Generate flashcards for this article
            cards = self._generate_cards_for_article(article, summary)
            
            # Add cards to the deck
            for card in cards:
                note = genanki.Note(
                    model=self.model,
                    fields=[
                        card['question'],
                        card['answer'],
                        f"{article.get('title', 'Unknown')} ({article.get('source', 'Unknown')})",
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
    
    def _generate_cards_for_article(self, article: Dict[str, Any], summary: str) -> List[Dict[str, str]]:
        """
        Generate flashcards for a single article.
        
        Args:
            article: Article dictionary
            summary: Article summary
            
        Returns:
            List of flashcard dictionaries with 'question' and 'answer' keys
        """
        cards = []
        title = article.get('title', 'Unknown Article')
        
        # Generate a question-answer pair based on the title
        title_card = self._generate_title_card(title, summary)
        if title_card:
            cards.append(title_card)
        
        # Generate additional cards based on the content
        content_cards = self._generate_content_cards(article, summary)
        cards.extend(content_cards)
        
        # Limit the number of cards per article
        return cards[:self.cards_per_article]
    
    def _generate_title_card(self, title: str, summary: str) -> Dict[str, str]:
        """
        Generate a flashcard based on the article title.
        
        Args:
            title: Article title
            summary: Article summary
            
        Returns:
            Flashcard dictionary with 'question' and 'answer' keys
        """
        # Remove any question marks from the title
        title = title.rstrip('?')
        
        # Create a question from the title
        question = f"What are the key points about {title}?"
        
        # Use the summary as the answer
        answer = summary
        
        return {
            'question': question,
            'answer': answer
        }
    
    def _generate_content_cards(self, article: Dict[str, Any], summary: str) -> List[Dict[str, str]]:
        """
        Generate flashcards based on the article content.
        
        Args:
            article: Article dictionary
            summary: Article summary
            
        Returns:
            List of flashcard dictionaries with 'question' and 'answer' keys
        """
        cards = []
        
        # Extract key sentences from the summary
        sentences = re.split(r'(?<=[.!?])\s+', summary)
        
        # Generate cards based on key information patterns
        for sentence in sentences:
            if len(sentence.split()) < 5:
                continue
                
            # Look for sentences with key medical terms or patterns
            if any(term in sentence.lower() for term in [
                'treatment', 'diagnosis', 'symptoms', 'management', 'protocol',
                'guideline', 'medication', 'drug', 'therapy', 'procedure',
                'risk factor', 'complication', 'prognosis', 'mortality'
            ]):
                # Create a question by replacing key information with a blank
                question = self._create_question_from_sentence(sentence)
                if question != sentence:  # Only add if we created a different question
                    cards.append({
                        'question': question,
                        'answer': sentence
                    })
        
        # If we couldn't generate enough content cards, create some generic ones
        if len(cards) < self.cards_per_article - 1:
            category = article.get('category', 'uncategorized')
            title = article.get('title', 'Unknown')
            
            # Add a generic question about the topic
            cards.append({
                'question': f"What is the recommended approach for {title.lower()}?",
                'answer': summary
            })
            
            # Add a question about clinical implications
            cards.append({
                'question': f"What are the clinical implications of {title.lower()}?",
                'answer': f"Based on {title}: {summary}"
            })
        
        return cards
    
    def _create_question_from_sentence(self, sentence: str) -> str:
        """
        Create a question by replacing key information in a sentence with a blank.
        
        Args:
            sentence: Sentence to convert to a question
            
        Returns:
            Question string
        """
        # Try to identify key medical terms or numbers to replace
        patterns = [
            (r'\b\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?\s*(?:mg|mcg|g|mL|L|%|mmol|units|hours|days)\b', 'dosage or measurement'),
            (r'\b(?:should|must|recommended to)\s+(\w+(?:\s+\w+){0,5})', 'recommended action'),
            (r'\b(?:increased|decreased|higher|lower|elevated|reduced)\s+(?:risk|chance|probability|likelihood|rate)\b', 'risk assessment'),
            (r'\b(?:first-line|second-line|initial|primary|secondary|alternative)\s+(?:treatment|therapy|management|approach|option)\b', 'treatment recommendation')
        ]
        
        modified = sentence
        for pattern, replacement in patterns:
            match = re.search(pattern, modified, re.IGNORECASE)
            if match:
                modified = modified[:match.start()] + f"[{replacement}]" + modified[match.end():]
                break
        
        # If no patterns matched, try to create a fill-in-the-blank question
        if modified == sentence:
            words = sentence.split()
            if len(words) >= 5:
                # Replace a random important word or phrase
                important_indices = []
                for i, word in enumerate(words):
                    if len(word) > 4 and word.lower() not in ['should', 'would', 'could', 'about', 'their', 'there', 'these', 'those']:
                        important_indices.append(i)
                
                if important_indices:
                    idx = random.choice(important_indices)
                    words[idx] = "[...]"
                    modified = ' '.join(words)
        
        # Convert to a question if it's not already
        if not modified.endswith('?'):
            modified += '?'
        
        return modified
