from django.db import models
import string
import logging
import os

logger = logging.getLogger(__name__)


class Sign(models.Model):
    word = models.CharField(max_length=100, unique=True, db_index=True)
    image = models.ImageField(upload_to='signs/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['word']
    
    def __str__(self):
        if self.word == ' ':
            return 'SPACE'
        return self.word
    
    def get_image_url(self):
        """
        Get the URL for the sign image with error handling.
        
        Returns:
            str: Image URL or placeholder URL if image is missing
        """
        try:
            if self.image and self.image.name:
                # Check if the file actually exists
                if hasattr(self.image, 'path') and os.path.exists(self.image.path):
                    return self.image.url
                else:
                    logger.warning(f"Image file missing for sign '{self.word}': {self.image.name}")
                    return '/static/images/placeholder.png'
            else:
                logger.debug(f"No image set for sign '{self.word}'")
                return '/static/images/placeholder.png'
        except Exception as e:
            logger.error(f"Error getting image URL for sign '{self.word}': {e}")
            return '/static/images/placeholder.png'
    
    def has_valid_image(self):
        """
        Check if the sign has a valid, accessible image file.
        
        Returns:
            bool: True if image exists and is accessible, False otherwise
        """
        try:
            if self.image and self.image.name:
                if hasattr(self.image, 'path'):
                    return os.path.exists(self.image.path)
                else:
                    # For remote storage, assume it exists if name is set
                    return True
            return False
        except Exception as e:
            logger.error(f"Error checking image validity for sign '{self.word}': {e}")
            return False
    
    @classmethod
    def get_signs_for_text(cls, text):
        """
        Convert text to individual letter signs for fingerspelling.
        Returns a list of Sign objects for each character.
        """
        signs = []
        for char in text.upper():
            if char.isalpha():
                try:
                    sign = cls.objects.get(word=char)
                    signs.append(sign)
                except cls.DoesNotExist:
                    logger.debug(f"Sign not found for character: {char}")
                    # Create a placeholder sign object for missing letters
                    placeholder_sign = cls(word=char, image=None)
                    signs.append(placeholder_sign)
                except Exception as e:
                    logger.error(f"Error retrieving sign for character '{char}': {e}")
                    placeholder_sign = cls(word=char, image=None)
                    signs.append(placeholder_sign)
            elif char == ' ':
                try:
                    space_sign = cls.objects.get(word=' ')
                    signs.append(space_sign)
                except cls.DoesNotExist:
                    logger.debug("Space sign not found in database")
                    # Create placeholder space sign
                    space_sign = cls(word=' ', image=None)
                    signs.append(space_sign)
                except Exception as e:
                    logger.error(f"Error retrieving space sign: {e}")
                    space_sign = cls(word=' ', image=None)
                    signs.append(space_sign)
            # Skip non-alphabetic characters except spaces
        return signs
