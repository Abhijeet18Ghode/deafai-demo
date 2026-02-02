"""
Text processing utilities for the sign language generator.
"""
import re
from typing import List, Tuple


class TextProcessor:
    """Handles text validation, sanitization, and word splitting."""
    
    # Configuration constants
    MAX_TEXT_LENGTH = 500
    MAX_WORD_LENGTH = 50
    ALLOWED_CHARACTERS = re.compile(r'^[a-zA-Z0-9\s\.,!?\-\'\"]+$')
    
    @classmethod
    def validate_text(cls, text: str) -> Tuple[bool, str]:
        """
        Validate text input according to system requirements.
        
        Args:
            text: Input text to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not text:
            return False, "Text input cannot be empty."
        
        if not isinstance(text, str):
            return False, "Text input must be a string."
        
        # Check length limits
        if len(text) > cls.MAX_TEXT_LENGTH:
            return False, f"Text input exceeds maximum length of {cls.MAX_TEXT_LENGTH} characters."
        
        # Check for supported characters
        if not cls.ALLOWED_CHARACTERS.match(text):
            return False, "Text contains unsupported characters. Only letters, numbers, spaces, and basic punctuation are allowed."
        
        return True, ""
    
    @classmethod
    def sanitize_text(cls, text: str) -> str:
        """
        Sanitize text input by removing extra whitespace and normalizing.
        
        Args:
            text: Input text to sanitize
            
        Returns:
            Sanitized text string
        """
        if not text:
            return ""
        
        # Remove leading/trailing whitespace and normalize internal whitespace
        sanitized = re.sub(r'\s+', ' ', text.strip())
        
        # Remove any remaining unsupported characters (keep only allowed ones)
        sanitized = re.sub(r'[^a-zA-Z0-9\s\.,!?\-\'\"]+', '', sanitized)
        
        return sanitized
    
    @classmethod
    def split_into_words(cls, text: str) -> List[str]:
        """
        Split text into individual words for sign lookup.
        
        Args:
            text: Input text to split
            
        Returns:
            List of words
        """
        if not text:
            return []
        
        # Split on whitespace and filter out empty strings
        words = [word.strip() for word in text.split() if word.strip()]
        
        # Validate individual word lengths
        validated_words = []
        for word in words:
            if len(word) <= cls.MAX_WORD_LENGTH:
                validated_words.append(word)
        
        return validated_words
    
    @classmethod
    def process_text(cls, text: str) -> Tuple[bool, List[str], str]:
        """
        Complete text processing pipeline: validate, sanitize, and split.
        
        Args:
            text: Input text to process
            
        Returns:
            Tuple of (is_valid, word_list, error_message)
        """
        # Validate input
        is_valid, error_message = cls.validate_text(text)
        if not is_valid:
            return False, [], error_message
        
        # Sanitize text
        sanitized_text = cls.sanitize_text(text)
        
        # Split into words
        words = cls.split_into_words(sanitized_text)
        
        if not words:
            return False, [], "No valid words found in the input text."
        
        return True, words, ""
    
    @classmethod
    def get_character_count(cls, text: str) -> int:
        """
        Get character count for display purposes.
        
        Args:
            text: Input text
            
        Returns:
            Character count
        """
        return len(text) if text else 0
    
    @classmethod
    def is_within_length_limit(cls, text: str) -> bool:
        """
        Check if text is within allowed length limits.
        
        Args:
            text: Input text to check
            
        Returns:
            True if within limits, False otherwise
        """
        return len(text) <= cls.MAX_TEXT_LENGTH if text else True