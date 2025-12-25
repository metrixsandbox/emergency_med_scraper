"""
Base summarizer module that defines the interface for all summarizers.
"""
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any

logger = logging.getLogger(__name__)

class BaseSummarizer(ABC):
    """Base class for all summarizers."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the summarizer with configuration.
        
        Args:
            config: Dictionary containing summarization configuration
        """
        self.max_length = config.get('max_length', 500)  # Increased from 150
        self.min_length = config.get('min_length', 200)  # Increased from 50
        self.config = config
        logger.info(f"Initialized {self.__class__.__name__}")
    
    @abstractmethod
    def summarize(self, text: str, title: str = "") -> str:
        """
        Generate a summary for the given text.
        
        Args:
            text: Text to summarize
            title: Optional title to help guide summarization
            
        Returns:
            Summary text
        """
        pass
