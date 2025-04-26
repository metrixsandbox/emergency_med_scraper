"""
Transformer-based summarizer for emergency medicine content.
"""
import logging
from typing import Dict, Any
import re

from emergency_med_scraper.summarizers.base_summarizer import BaseSummarizer

logger = logging.getLogger(__name__)

class TransformerSummarizer(BaseSummarizer):
    """Summarizer using transformer models from Hugging Face."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the transformer summarizer."""
        super().__init__(config)
        self.model_name = config.get('model', 'facebook/bart-large-cnn')
        self._model = None
        self._tokenizer = None
    
    def _load_model(self):
        """Load the transformer model and tokenizer."""
        if self._model is None or self._tokenizer is None:
            try:
                from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
                
                logger.info(f"Loading transformer model: {self.model_name}")
                self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self._model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name)
                logger.info("Model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading transformer model: {str(e)}")
                raise
    
    def summarize(self, text: str, title: str = "") -> str:
        """
        Generate a summary using transformer models.
        
        Args:
            text: Text to summarize
            title: Optional title to help guide summarization
            
        Returns:
            Summary text
        """
        if not text:
            return ""
        
        logger.info(f"Generating summary using transformer model: {self.model_name}")
        
        try:
            # Clean and prepare the text
            clean_text = self._clean_text(text)
            
            # Add title if provided
            if title:
                input_text = f"{title}: {clean_text}"
            else:
                input_text = clean_text
            
            # Load the model if not already loaded
            self._load_model()
            
            # Truncate input if too long
            max_input_length = self._tokenizer.model_max_length
            input_ids = self._tokenizer.encode(input_text, return_tensors="pt", truncation=True, max_length=max_input_length)
            
            # Generate summary
            summary_ids = self._model.generate(
                input_ids,
                max_length=self.max_length,
                min_length=self.min_length,
                length_penalty=2.0,
                num_beams=4,
                early_stopping=True
            )
            
            summary = self._tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary with transformer: {str(e)}")
            # Fallback to a simple extractive summary
            sentences = re.split(r'(?<=[.!?])\s+', clean_text)
            return ' '.join(sentences[:min(5, len(sentences))])
    
    def _clean_text(self, text: str) -> str:
        """
        Clean the text for summarization.
        
        Args:
            text: Text to clean
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove URLs
        text = re.sub(r'http\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        return text
