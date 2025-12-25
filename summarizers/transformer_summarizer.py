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
        # Use a more powerful model for better summaries
        self.model_name = config.get('model', 'google/flan-t5-large')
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
            
            # Create a detailed prompt for medical content
            prompt = (
                "Provide a COMPREHENSIVE and DETAILED summary of the following emergency medicine article. "
                "DO NOT TRUNCATE OR SHORTEN THE SUMMARY. Include ALL of the following:\n"
                "1. Complete step-by-step clinical procedures with ALL details\n"
                "2. ALL medication dosages with exact numbers and administration routes\n"
                "3. ALL diagnostic criteria and clinical findings\n"
                "4. Complete treatment protocols and management strategies\n"
                "5. Any relevant research findings or evidence\n\n"
                "The summary should be thorough and contain all critical information from the original text.\n\n"
            )
            
            if title:
                input_text = f"{prompt}{title}: {clean_text}"
            else:
                input_text = f"{prompt}{clean_text}"
            
            # Load the model if not already loaded
            self._load_model()
            
            # Truncate input if too long
            max_input_length = self._tokenizer.model_max_length
            input_ids = self._tokenizer.encode(input_text, return_tensors="pt", truncation=True, max_length=max_input_length)
            
            # Generate summary with improved parameters for more detail
            summary_ids = self._model.generate(
                input_ids,
                max_length=self.max_length,
                min_length=self.min_length,
                length_penalty=1.5,  # Reduced to encourage longer summaries
                num_beams=5,  # Increased for better search
                early_stopping=False,  # Disable early stopping
                repetition_penalty=1.2,  # Discourage repetition
                do_sample=True,  # Enable sampling for more varied output
                top_p=0.95,  # Use nucleus sampling
                temperature=0.7  # Lower temperature for more focused output
            )
            
            summary = self._tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            
            # Post-process to highlight important medical information
            summary = self._highlight_medical_info(summary)
            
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
        
    def _highlight_medical_info(self, summary: str) -> str:
        """
        Post-process summary to highlight medical information.
        
        Args:
            summary: The generated summary text
            
        Returns:
            Enhanced summary with highlighted medical information
        """
        # Identify and format medication dosages (e.g., "5 mg", "10-20 mcg/kg")
        dosage_pattern = r'(\d+(?:\.\d+)?(?:\s*-\s*\d+(?:\.\d+)?)?)\s*(mg|mcg|g|ml|units|mEq|mmol|µg|ng|IU)/?(kg|m2|hr|min|day|dose|h|d)?'
        summary = re.sub(dosage_pattern, r'\1 \2/\3', summary)
        
        # Add section headers if they don't exist
        if 'procedure' in summary.lower() and not re.search(r'procedure[s]?:\s*', summary, re.IGNORECASE):
            summary = re.sub(r'(?i)(\b(?:procedure|step|technique)s?\b)', r'\nProcedure: \1', summary, count=1)
            
        if 'dose' in summary.lower() and not re.search(r'dosage[s]?:|dose[s]?:|medication[s]?:', summary, re.IGNORECASE):
            summary = re.sub(r'(?i)(\b(?:dose|dosage|medication)s?\b)', r'\nMedication: \1', summary, count=1)
            
        if 'diagnos' in summary.lower() and not re.search(r'diagnos(?:is|tic)\s*criteria:', summary, re.IGNORECASE):
            summary = re.sub(r'(?i)(\b(?:diagnos(?:is|tic)|criteria)\b)', r'\nDiagnostic Criteria: \1', summary, count=1)
            
        if 'treat' in summary.lower() and not re.search(r'treatment:|therapy:|management:', summary, re.IGNORECASE):
            summary = re.sub(r'(?i)(\b(?:treat(?:ment)?|therap(?:y|ies)|management)\b)', r'\nTreatment: \1', summary, count=1)
        
        return summary
