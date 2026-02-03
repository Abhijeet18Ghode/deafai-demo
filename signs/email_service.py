"""
Email service for sending OTP and other notifications.
"""
import logging
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)


class EmailService:
    """Service for sending emails."""
    
    @staticmethod
    def send_otp_email(email, otp_code, purpose='registration'):
        """
        Send OTP verification email.
        
        Args:
            email (str): Recipient email address
            otp_code (str): 6-digit OTP code
            purpose (str): Purpose of OTP ('registration' or 'password_reset')
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            if purpose == 'registration':
                subject = 'Verify Your Email - Sign Language Generator'
                message = f"""
Hello!

Thank you for registering with Sign Language Generator.

Your verification code is: {otp_code}

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email.

Best regards,
Sign Language Generator Team
                """
            else:  # password_reset
                subject = 'Password Reset Code - Sign Language Generator'
                message = f"""
Hello!

You requested to reset your password for Sign Language Generator.

Your password reset code is: {otp_code}

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email and your password will remain unchanged.

Best regards,
Sign Language Generator Team
                """
            
            # Send email
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            logger.info(f"OTP email sent successfully to {email} for {purpose}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send OTP email to {email}: {e}")
            return False
    
    @staticmethod
    def send_welcome_email(email, username):
        """
        Send welcome email after successful registration.
        
        Args:
            email (str): Recipient email address
            username (str): Username of the new user
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            subject = 'Welcome to Sign Language Generator!'
            message = f"""
Hello {username}!

Welcome to Sign Language Generator!

Your account has been successfully created. You can now log in and start converting text to sign language.

Features you can explore:
- Convert text to American Sign Language (ASL) representations
- Learn sign language alphabet
- Practice with interactive visualizations

Thank you for joining our community!

Best regards,
Sign Language Generator Team
            """
            
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            logger.info(f"Welcome email sent successfully to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send welcome email to {email}: {e}")
            return False
    
    @staticmethod
    def send_password_reset_confirmation(email, username):
        """
        Send confirmation email after successful password reset.
        
        Args:
            email (str): Recipient email address
            username (str): Username of the user
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            subject = 'Password Reset Successful - Sign Language Generator'
            message = f"""
Hello {username}!

Your password has been successfully reset.

If you didn't make this change, please contact us immediately.

Best regards,
Sign Language Generator Team
            """
            
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            logger.info(f"Password reset confirmation email sent to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send password reset confirmation to {email}: {e}")
            return False
