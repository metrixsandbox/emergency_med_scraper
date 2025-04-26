"""
NLTK-based summarizer for emergency medicine content.
"""
import logging
import re
import nltk
from typing import Dict, Any, List
from nltk.tokenize import sent_tokenize
from nltk.corpus import stopwords
from nltk.cluster.util import cosine_distance
import numpy as np

from emergency_med_scraper.summarizers.base_summarizer import BaseSummarizer

logger = logging.getLogger(__name__)

class NLTKSummarizer(BaseSummarizer):
    """Summarizer using NLTK extractive summarization."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the NLTK summarizer."""
        super().__init__(config)
        # Download required NLTK resources
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
        except Exception as e:
            logger.warning(f"Failed to download NLTK resources: {str(e)}")
    
    def summarize(self, text: str, title: str = "") -> str:
        """
        Generate a summary using NLTK extractive summarization.
        
        Args:
            text: Text to summarize
            title: Optional title to help guide summarization
            
        Returns:
            Summary text
        """
        if not text:
            return ""
        
        logger.info("Generating summary using NLTK")
        
        try:
            # Clean the text
            clean_text = self._clean_text(text)
            
            # Tokenize sentences
            sentences = sent_tokenize(clean_text)
            
            if len(sentences) <= 3:
                # If there are very few sentences, return the original text
                return text
            
            # Calculate sentence similarity matrix
            similarity_matrix = self._build_similarity_matrix(sentences)
            
            # Calculate sentence scores using PageRank-like algorithm
            sentence_scores = self._calculate_sentence_scores(similarity_matrix)
            
            # Determine number of sentences for summary
            num_sentences = min(
                max(int(len(sentences) * 0.3), self.min_length // 20),
                self.max_length // 20
            )
            
            # Get the most important sentences
            ranked_sentences = [
                (idx, score) for idx, score in enumerate(sentence_scores)
            ]
            ranked_sentences.sort(key=lambda x: x[1], reverse=True)
            
            top_sentence_indices = [idx for idx, _ in ranked_sentences[:num_sentences]]
            top_sentence_indices.sort()  # Sort by position in the original text
            
            # Create the summary
            summary_sentences = [sentences[idx] for idx in top_sentence_indices]
            summary = ' '.join(summary_sentences)
            
            # Add title if provided
            if title:
                summary = f"{title}\n\n{summary}"
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            # Return a portion of the original text as fallback
            words = text.split()
            return ' '.join(words[:self.max_length])
    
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
        
        # Remove special characters and digits
        text = re.sub(r'[^\w\s.]', '', text)
        
        return text
    
    def _sentence_similarity(self, sent1: str, sent2: str) -> float:
        """
        Calculate similarity between two sentences.
        
        Args:
            sent1: First sentence
            sent2: Second sentence
            
        Returns:
            Similarity score between 0 and 1
        """
        stop_words = set(stopwords.words('english'))
        
        # Convert sentences to lowercase and tokenize
        words1 = [word.lower() for word in sent1.split() if word.lower() not in stop_words]
        words2 = [word.lower() for word in sent2.split() if word.lower() not in stop_words]
        
        # Create a set of all unique words
        all_words = list(set(words1 + words2))
        
        # Create word vectors
        vector1 = [1 if word in words1 else 0 for word in all_words]
        vector2 = [1 if word in words2 else 0 for word in all_words]
        
        # Calculate cosine similarity
        if not any(vector1) or not any(vector2):
            return 0.0
        
        return 1 - cosine_distance(vector1, vector2)
    
    def _build_similarity_matrix(self, sentences: List[str]) -> np.ndarray:
        """
        Build similarity matrix for sentences.
        
        Args:
            sentences: List of sentences
            
        Returns:
            Similarity matrix
        """
        # Create an empty similarity matrix
        similarity_matrix = np.zeros((len(sentences), len(sentences)))
        
        # Calculate similarity for each pair of sentences
        for i in range(len(sentences)):
            for j in range(len(sentences)):
                if i != j:
                    similarity_matrix[i][j] = self._sentence_similarity(
                        sentences[i], sentences[j]
                    )
        
        return similarity_matrix
    
    def _calculate_sentence_scores(self, similarity_matrix: np.ndarray) -> np.ndarray:
        """
        Calculate sentence scores using PageRank-like algorithm.
        
        Args:
            similarity_matrix: Similarity matrix
            
        Returns:
            Array of sentence scores
        """
        # Constants for PageRank
        damping = 0.85
        epsilon = 1e-4
        max_iterations = 100
        
        # Initialize scores
        n = similarity_matrix.shape[0]
        scores = np.ones(n) / n
        
        # Calculate row sums
        row_sums = similarity_matrix.sum(axis=1)
        row_sums[row_sums == 0] = 1  # Avoid division by zero
        
        # Normalize the similarity matrix
        norm_matrix = similarity_matrix / row_sums[:, np.newaxis]
        
        # PageRank iterations
        prev_scores = np.zeros(n)
        for _ in range(max_iterations):
            prev_scores = scores.copy()
            scores = (1 - damping) / n + damping * (norm_matrix.T @ scores)
            
            # Check convergence
            if np.linalg.norm(scores - prev_scores) < epsilon:
                break
        
        return scores
