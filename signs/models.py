from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import string
import logging
import os
import random

logger = logging.getLogger(__name__)


class Sign(models.Model):
    SIGN_LANGUAGE_CHOICES = [
        ('ASL', 'American Sign Language'),
        ('ISL', 'Indian Sign Language'),
    ]
    
    SIGN_TYPE_CHOICES = [
        ('letter', 'Letter'),
        ('number', 'Number'),
        ('space', 'Space'),
    ]
    
    word = models.CharField(max_length=100, db_index=True)
    sign_language = models.CharField(max_length=3, choices=SIGN_LANGUAGE_CHOICES, default='ASL', db_index=True)
    sign_type = models.CharField(max_length=10, choices=SIGN_TYPE_CHOICES, default='letter', db_index=True)
    image = models.ImageField(upload_to='signs/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['sign_language', 'sign_type', 'word']
        unique_together = ['word', 'sign_language', 'sign_type']
        indexes = [
            models.Index(fields=['word', 'sign_language', 'sign_type']),
            models.Index(fields=['sign_language', 'sign_type']),
        ]
    
    def __str__(self):
        if self.word == ' ':
            return f'{self.sign_language} - SPACE'
        return f'{self.sign_language} - {self.word} ({self.sign_type})'
    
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
    def get_signs_for_text(cls, text, sign_language='ASL'):
        """
        Convert text to individual letter and number signs for fingerspelling.
        Returns a list of Sign objects for each character.
        
        Args:
            text (str): Text to convert
            sign_language (str): Sign language type ('ASL' or 'ISL')
        """
        signs = []
        for char in text.upper():
            if char.isalpha():
                try:
                    sign = cls.objects.get(word=char, sign_language=sign_language, sign_type='letter')
                    signs.append(sign)
                except cls.DoesNotExist:
                    logger.debug(f"Sign not found for character: {char} in {sign_language}")
                    # Create a placeholder sign object for missing letters
                    placeholder_sign = cls(word=char, sign_language=sign_language, sign_type='letter', image=None)
                    signs.append(placeholder_sign)
                except Exception as e:
                    logger.error(f"Error retrieving sign for character '{char}' in {sign_language}: {e}")
                    placeholder_sign = cls(word=char, sign_language=sign_language, sign_type='letter', image=None)
                    signs.append(placeholder_sign)
            elif char.isdigit():
                try:
                    # Numbers are stored with ASL for now, but we can extend this
                    sign = cls.objects.get(word=char, sign_language='ASL', sign_type='number')
                    signs.append(sign)
                except cls.DoesNotExist:
                    logger.debug(f"Number sign not found for: {char}")
                    # Create placeholder number sign
                    placeholder_sign = cls(word=char, sign_language='ASL', sign_type='number', image=None)
                    signs.append(placeholder_sign)
                except Exception as e:
                    logger.error(f"Error retrieving number sign for '{char}': {e}")
                    placeholder_sign = cls(word=char, sign_language='ASL', sign_type='number', image=None)
                    signs.append(placeholder_sign)
            elif char == ' ':
                try:
                    space_sign = cls.objects.get(word=' ', sign_language=sign_language, sign_type='space')
                    signs.append(space_sign)
                except cls.DoesNotExist:
                    logger.debug(f"Space sign not found in {sign_language}")
                    # Create placeholder space sign
                    space_sign = cls(word=' ', sign_language=sign_language, sign_type='space', image=None)
                    signs.append(space_sign)
                except Exception as e:
                    logger.error(f"Error retrieving space sign in {sign_language}: {e}")
                    space_sign = cls(word=' ', sign_language=sign_language, sign_type='space', image=None)
                    signs.append(space_sign)
            # Skip other characters (punctuation, etc.)
        return signs


class OTPVerification(models.Model):
    """Model to store OTP verification codes for email verification."""
    
    OTP_PURPOSE_CHOICES = [
        ('registration', 'Registration'),
        ('password_reset', 'Password Reset'),
    ]
    
    email = models.EmailField(db_index=True)
    otp_code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, choices=OTP_PURPOSE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_verified = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)
    
    # Store temporary user data for registration
    temp_username = models.CharField(max_length=150, blank=True, null=True)
    temp_password = models.CharField(max_length=255, blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email', 'purpose', 'is_verified']),
        ]
    
    def __str__(self):
        return f"{self.email} - {self.purpose} - {self.otp_code}"
    
    @classmethod
    def generate_otp(cls):
        """Generate a random 6-digit OTP."""
        return ''.join([str(random.randint(0, 9)) for _ in range(6)])
    
    @classmethod
    def create_otp(cls, email, purpose, username=None, password=None):
        """Create a new OTP for the given email and purpose."""
        # Invalidate any existing OTPs for this email and purpose
        cls.objects.filter(
            email=email,
            purpose=purpose,
            is_verified=False
        ).update(is_verified=True)  # Mark as used
        
        otp_code = cls.generate_otp()
        expires_at = timezone.now() + timedelta(minutes=10)  # OTP valid for 10 minutes
        
        otp = cls.objects.create(
            email=email,
            otp_code=otp_code,
            purpose=purpose,
            expires_at=expires_at,
            temp_username=username,
            temp_password=password
        )
        
        logger.info(f"OTP created for {email} - Purpose: {purpose}")
        return otp
    
    def is_expired(self):
        """Check if the OTP has expired."""
        return timezone.now() > self.expires_at
    
    def verify_otp(self, otp_code):
        """Verify the OTP code."""
        self.attempts += 1
        self.save()
        
        if self.attempts > 5:
            logger.warning(f"Too many OTP attempts for {self.email}")
            return False, "Too many attempts. Please request a new OTP."
        
        if self.is_expired():
            logger.warning(f"Expired OTP used for {self.email}")
            return False, "OTP has expired. Please request a new one."
        
        if self.is_verified:
            logger.warning(f"Already verified OTP used for {self.email}")
            return False, "This OTP has already been used."
        
        if self.otp_code == otp_code:
            self.is_verified = True
            self.save()
            logger.info(f"OTP verified successfully for {self.email}")
            return True, "OTP verified successfully."
        else:
            logger.warning(f"Invalid OTP attempt for {self.email}")
            return False, "Invalid OTP code."
    
    @classmethod
    def cleanup_expired(cls):
        """Delete expired OTPs older than 24 hours."""
        cutoff_time = timezone.now() - timedelta(hours=24)
        deleted_count = cls.objects.filter(created_at__lt=cutoff_time).delete()[0]
        if deleted_count > 0:
            logger.info(f"Cleaned up {deleted_count} expired OTP records")
        return deleted_count
