"""
Helper utilities for the emergency medicine scraper.
"""
import os
import logging
import hashlib
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)

def create_cache_key(url: str) -> str:
    """
    Create a cache key from a URL.
    
    Args:
        url: URL to create key from
        
    Returns:
        Cache key string
    """
    return hashlib.md5(url.encode()).hexdigest()

def ensure_directory(directory: str) -> None:
    """
    Ensure a directory exists.
    
    Args:
        directory: Directory path
    """
    os.makedirs(directory, exist_ok=True)

def format_date(date_obj: datetime) -> str:
    """
    Format a datetime object as a string.
    
    Args:
        date_obj: Datetime object
        
    Returns:
        Formatted date string
    """
    return date_obj.strftime('%Y-%m-%d')

def truncate_text(text: str, max_length: int = 100) -> str:
    """
    Truncate text to a maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + '...'

def clean_filename(filename: str) -> str:
    """
    Clean a string to be used as a filename.
    
    Args:
        filename: Original filename
        
    Returns:
        Cleaned filename
    """
    # Replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 100:
        filename = filename[:97] + '...'
    
    return filename
