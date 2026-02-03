"""
Sign lookup services for the sign language generator.
"""
import logging
from typing import List, Optional, Dict, Any
from django.conf import settings
from django.db import DatabaseError, IntegrityError
from django.core.exceptions import ValidationError
from .models import Sign

logger = logging.getLogger(__name__)


class SignLookupService:
    """Service class for looking up sign language representations."""
    
    PLACEHOLDER_IMAGE_URL = '/static/images/placeholder.png'
    
    @classmethod
    def lookup_sign(cls, word: str) -> Optional[Sign]:
        """
        Look up a single sign by word using case-insensitive matching.
        
        Args:
            word: The word to look up
            
        Returns:
            Sign object if found, None otherwise
        """
        if not word:
            return None
        
        try:
            # Case-insensitive lookup
            return Sign.objects.get(word__iexact=word.strip())
        except Sign.DoesNotExist:
            logger.debug(f"Sign not found for word: {word}")
            return None
        except DatabaseError as e:
            logger.error(f"Database error looking up sign for word '{word}': {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error looking up sign for word '{word}': {e}")
            return None
    
    @classmethod
    def lookup_signs(cls, words: List[str]) -> List[Dict[str, Any]]:
        """
        Look up multiple signs and return results with fallback handling.
        
        Args:
            words: List of words to look up
            
        Returns:
            List of dictionaries containing sign information
        """
        results = []
        
        for word in words:
            try:
                sign_data = cls._get_sign_data(word)
                results.append(sign_data)
            except Exception as e:
                logger.error(f"Error processing word '{word}': {e}")
                # Add placeholder data for failed lookups
                results.append(cls.get_placeholder_data(word))
        
        return results
    
    @classmethod
    def _get_sign_data(cls, word: str) -> Dict[str, Any]:
        """
        Get sign data for a single word with fallback logic.
        
        Args:
            word: The word to get sign data for
            
        Returns:
            Dictionary containing sign information
        """
        try:
            sign = cls.lookup_sign(word)
            
            if sign and sign.image:
                # Check if image file actually exists
                try:
                    image_url = sign.get_image_url()
                    return {
                        'word': word,
                        'sign_found': True,
                        'image_url': image_url,
                        'sign_id': sign.id,
                        'has_image': True,
                        'error': None
                    }
                except Exception as e:
                    logger.warning(f"Image file error for sign '{word}': {e}")
                    return {
                        'word': word,
                        'sign_found': True,
                        'image_url': cls.PLACEHOLDER_IMAGE_URL,
                        'sign_id': sign.id,
                        'has_image': False,
                        'error': 'Image file not accessible'
                    }
            elif sign and not sign.image:
                # Sign exists but no image
                logger.info(f"Sign found for '{word}' but no image available")
                return {
                    'word': word,
                    'sign_found': True,
                    'image_url': cls.PLACEHOLDER_IMAGE_URL,
                    'sign_id': sign.id,
                    'has_image': False,
                    'error': 'No image available'
                }
            else:
                # No sign found
                return {
                    'word': word,
                    'sign_found': False,
                    'image_url': cls.PLACEHOLDER_IMAGE_URL,
                    'sign_id': None,
                    'has_image': False,
                    'error': 'Sign not found in database'
                }
        except Exception as e:
            logger.error(f"Unexpected error getting sign data for '{word}': {e}")
            return cls.get_placeholder_data(word)
    
    @classmethod
    def get_signs_for_text(cls, text: str, sign_language: str = 'ASL') -> Dict[str, Any]:
        """
        Process text and return comprehensive sign data using letter-by-letter fingerspelling.
        
        Args:
            text: Text string to process
            sign_language: Sign language type ('ASL' or 'ISL')
            
        Returns:
            Dictionary containing processing results and statistics
        """
        if not text:
            return {
                'signs': [],
                'total_characters': 0,
                'found_signs': 0,
                'missing_signs': 0,
                'success_rate': 0.0,
                'errors': [],
                'sign_language': sign_language
            }
        
        try:
            from .models import Sign
            
            # Use the Sign model's letter-by-letter processing with language support
            sign_objects = Sign.get_signs_for_text(text, sign_language)
            
            # Convert Sign objects to data dictionaries
            signs_data = []
            found_count = 0
            errors = []
            
            for sign_obj in sign_objects:
                try:
                    if sign_obj.pk:  # Real sign from database
                        sign_data = {
                            'word': sign_obj.word,
                            'sign_found': True,
                            'image_url': sign_obj.get_image_url(),
                            'sign_id': sign_obj.id,
                            'has_image': sign_obj.has_valid_image(),
                            'sign_language': sign_obj.sign_language,
                            'sign_type': sign_obj.sign_type,
                            'error': None
                        }
                        found_count += 1
                    else:  # Placeholder sign
                        sign_data = {
                            'word': sign_obj.word,
                            'sign_found': False,
                            'image_url': cls.PLACEHOLDER_IMAGE_URL,
                            'sign_id': None,
                            'has_image': False,
                            'sign_language': sign_obj.sign_language,
                            'sign_type': sign_obj.sign_type,
                            'error': 'Sign not found in database'
                        }
                        errors.append(f"Sign not found for character: {sign_obj.word} ({sign_obj.sign_type})")
                    
                    signs_data.append(sign_data)
                    
                except Exception as e:
                    logger.error(f"Error processing sign object for '{sign_obj.word}': {e}")
                    signs_data.append(cls.get_placeholder_data(sign_obj.word, sign_language))
                    errors.append(f"Error processing character: {sign_obj.word}")
            
            # Calculate statistics (count letters, numbers, and spaces)
            total_characters = len([c for c in text if c.isalnum() or c == ' '])
            missing_signs = total_characters - found_count
            success_rate = (found_count / total_characters) * 100 if total_characters > 0 else 0.0
            
            return {
                'signs': signs_data,
                'total_characters': total_characters,
                'found_signs': found_count,
                'missing_signs': missing_signs,
                'success_rate': round(success_rate, 1),
                'errors': errors,
                'sign_language': sign_language
            }
            
        except Exception as e:
            logger.error(f"Error processing text '{text}' in {sign_language}: {e}")
            # Create placeholder data for each character
            placeholder_signs = []
            for char in text:
                if char.isalnum() or char == ' ':
                    placeholder_signs.append(cls.get_placeholder_data(char, sign_language))
            
            return {
                'signs': placeholder_signs,
                'total_characters': len(placeholder_signs),
                'found_signs': 0,
                'missing_signs': len(placeholder_signs),
                'success_rate': 0.0,
                'errors': [f'System error: {str(e)}'],
                'sign_language': sign_language
            }
    
    @classmethod
    def check_sign_availability(cls, words: List[str]) -> Dict[str, bool]:
        """
        Check which words have available signs without full lookup.
        
        Args:
            words: List of words to check
            
        Returns:
            Dictionary mapping words to availability status
        """
        availability = {}
        
        for word in words:
            try:
                sign = cls.lookup_sign(word)
                availability[word] = sign is not None and sign.image
            except Exception as e:
                logger.error(f"Error checking availability for word '{word}': {e}")
                availability[word] = False
        
        return availability
    
    @classmethod
    def get_placeholder_data(cls, word: str, sign_language: str = 'ASL') -> Dict[str, Any]:
        """
        Get placeholder data for a missing sign.
        
        Args:
            word: The word that doesn't have a sign
            sign_language: The sign language type
            
        Returns:
            Dictionary containing placeholder information
        """
        # Determine sign type
        if word.isalpha():
            sign_type = 'letter'
        elif word.isdigit():
            sign_type = 'number'
        elif word == ' ':
            sign_type = 'space'
        else:
            sign_type = 'unknown'
            
        return {
            'word': word,
            'sign_found': False,
            'image_url': cls.PLACEHOLDER_IMAGE_URL,
            'sign_id': None,
            'has_image': False,
            'is_placeholder': True,
            'sign_language': sign_language,
            'sign_type': sign_type,
            'error': 'Sign not available'
        }
    
    @classmethod
    def bulk_lookup_exists(cls, words: List[str]) -> Dict[str, bool]:
        """
        Efficiently check if multiple words exist in the database.
        
        Args:
            words: List of words to check
            
        Returns:
            Dictionary mapping words to existence status
        """
        if not words:
            return {}
        
        try:
            # Use case-insensitive lookup with __in for efficiency
            # Note: Django doesn't support iexact__in, so we use icontains or individual queries
            existing_words = Sign.objects.filter(
                word__in=[word.strip() for word in words]
            ).values_list('word', flat=True)
            
            # Create lookup dictionary (case-insensitive)
            existing_set = {word.lower() for word in existing_words}
            
            return {word: word.lower() in existing_set for word in words}
        except DatabaseError as e:
            logger.error(f"Database error in bulk lookup: {e}")
            return {word: False for word in words}
        except Exception as e:
            logger.error(f"Unexpected error in bulk lookup: {e}")
            return {word: False for word in words}
    
    @classmethod
    def validate_database_connection(cls) -> bool:
        """
        Validate that the database connection is working.
        
        Returns:
            True if database is accessible, False otherwise
        """
        try:
            # Simple query to test database connection
            Sign.objects.count()
            return True
        except DatabaseError as e:
            logger.error(f"Database connection error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected database error: {e}")
            return False