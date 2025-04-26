"""
Factory for creating summarizers based on configuration.
"""
import logging
from typing import Dict, Any

from emergency_med_scraper.summarizers.base_summarizer import BaseSummarizer
from emergency_med_scraper.summarizers.nltk_summarizer import NLTKSummarizer
from emergency_med_scraper.summarizers.transformer_summarizer import TransformerSummarizer
from emergency_med_scraper.config import SUMMARIZATION

logger = logging.getLogger(__name__)

class SummarizerFactory:
    """Factory for creating summarizers."""
    
    @staticmethod
    def create_summarizer() -> BaseSummarizer:
        """
        Create a summarizer based on configuration.
        
        Returns:
            Appropriate summarizer instance
            
        Raises:
            ValueError: If summarization method is not supported
        """
        method = SUMMARIZATION.get('method', 'transformers')
        
        if method == 'nltk':
            return NLTKSummarizer(SUMMARIZATION)
        elif method == 'transformers':
            return TransformerSummarizer(SUMMARIZATION)
        else:
            raise ValueError(f"Unsupported summarization method: {method}")
