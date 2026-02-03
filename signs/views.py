from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib.auth.models import User
from django import forms
from django.contrib import messages
from django.http import JsonResponse
from django.db import DatabaseError
from django.core.exceptions import ValidationError
import logging
from .utils import TextProcessor
from .services import SignLookupService

logger = logging.getLogger(__name__)

# Create your views here.

class CustomUserCreationForm(UserCreationForm):
    """Custom user creation form with email field."""
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')
    
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add Bootstrap classes to form fields
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'username':
                field.help_text = 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'
            elif field_name == 'password1':
                field.help_text = 'Your password must contain at least 8 characters and cannot be entirely numeric.'
            elif field_name == 'password2':
                field.help_text = 'Enter the same password as before, for verification.'
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user

class HomeView(LoginRequiredMixin, TemplateView):
    """Main home view for the sign language generator."""
    template_name = 'signs/home.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        """Add text processing limits and available languages to context."""
        context = super().get_context_data(**kwargs)
        context.update({
            'max_text_length': TextProcessor.MAX_TEXT_LENGTH,
            'available_languages': [
                {'code': 'ASL', 'name': 'American Sign Language'},
                {'code': 'ISL', 'name': 'Indian Sign Language'}
            ]
        })
        return context

class ProcessTextView(LoginRequiredMixin, TemplateView):
    """View for processing text input and displaying signs."""
    template_name = 'signs/process_text.html'
    login_url = '/login/'
    
    def get_context_data(self, **kwargs):
        """Add text processing results to context."""
        context = super().get_context_data(**kwargs)
        
        # Get text and sign language from GET or POST parameters
        text_input = self.request.GET.get('text', '') or self.request.POST.get('text', '')
        sign_language = self.request.GET.get('sign_language') or self.request.POST.get('sign_language')
        
        # Handle the case where sign_language might be None
        if not sign_language:
            sign_language = 'ASL'
        
        # Validate sign language
        if sign_language not in ['ASL', 'ISL']:
            sign_language = 'ASL'
            sign_language = 'ASL'
        
        if text_input:
            try:
                # Process the text using our utilities
                is_valid, words, error_message = TextProcessor.process_text(text_input)
                
                if is_valid:
                    # Check database connection before processing
                    if not SignLookupService.validate_database_connection():
                        logger.error("Database connection failed during text processing")
                        context.update({
                            'text_input': text_input,
                            'sign_language': sign_language,
                            'processing_successful': False,
                            'error_message': 'We are experiencing technical difficulties. Please try again later.',
                            'words': [],
                            'signs_data': [],
                            'system_error': True
                        })
                    else:
                        # Look up signs for the text using letter-by-letter processing
                        sign_results = SignLookupService.get_signs_for_text(text_input, sign_language)
                        
                        # Check for any system errors in the results
                        system_errors = [error for error in sign_results.get('errors', []) if 'System error' in error]
                        
                        context.update({
                            'text_input': text_input,
                            'sign_language': sign_language,
                            'signs_data': sign_results['signs'],
                            'total_characters': sign_results['total_characters'],
                            'found_signs': sign_results['found_signs'],
                            'missing_signs': sign_results['missing_signs'],
                            'success_rate': sign_results['success_rate'],
                            'processing_successful': True,
                            'error_message': None,
                            'system_errors': system_errors,
                            'has_system_errors': len(system_errors) > 0
                        })
                else:
                    context.update({
                        'text_input': text_input,
                        'sign_language': sign_language,
                        'processing_successful': False,
                        'error_message': error_message,
                        'words': [],
                        'signs_data': [],
                        'system_error': False
                    })
            except DatabaseError as e:
                logger.error(f"Database error during text processing: {e}")
                context.update({
                    'text_input': text_input,
                    'sign_language': sign_language,
                    'processing_successful': False,
                    'error_message': 'We are experiencing database issues. Please try again later.',
                    'words': [],
                    'signs_data': [],
                    'system_error': True
                })
            except Exception as e:
                logger.error(f"Unexpected error during text processing: {e}")
                context.update({
                    'text_input': text_input,
                    'sign_language': sign_language,
                    'processing_successful': False,
                    'error_message': 'An unexpected error occurred. Please try again.',
                    'words': [],
                    'signs_data': [],
                    'system_error': True
                })
        else:
            context.update({
                'text_input': '',
                'sign_language': sign_language,
                'processing_successful': None,
                'error_message': None,
                'words': [],
                'signs_data': [],
                'system_error': False
            })
        
        # Add text processing limits and available languages for the template
        context.update({
            'max_text_length': TextProcessor.MAX_TEXT_LENGTH,
            'character_count': TextProcessor.get_character_count(text_input),
            'available_languages': [
                {'code': 'ASL', 'name': 'American Sign Language'},
                {'code': 'ISL', 'name': 'Indian Sign Language'}
            ]
        })
        
        return context
    
    def post(self, request, *args, **kwargs):
        """Handle POST requests for text processing."""
        return self.get(request, *args, **kwargs)

class SignUpView(CreateView):
    """User registration view."""
    form_class = CustomUserCreationForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('signs:login')
    
    def form_valid(self, form):
        """Add success message when user is created."""
        try:
            response = super().form_valid(form)
            messages.success(self.request, 'Account created successfully! You can now log in.')
            logger.info(f"New user registered: {form.cleaned_data.get('username')}")
            return response
        except DatabaseError as e:
            logger.error(f"Database error during user registration: {e}")
            messages.error(self.request, 'We are experiencing technical difficulties. Please try again later.')
            return self.form_invalid(form)
        except Exception as e:
            logger.error(f"Unexpected error during user registration: {e}")
            messages.error(self.request, 'An unexpected error occurred during registration. Please try again.')
            return self.form_invalid(form)
    
    def form_invalid(self, form):
        """Handle form validation errors."""
        logger.warning(f"User registration failed with errors: {form.errors}")
        return super().form_invalid(form)

class ValidateTextView(LoginRequiredMixin, TemplateView):
    """API endpoint for real-time text validation."""
    
    def get(self, request, *args, **kwargs):
        """Handle GET requests for text validation."""
        text = request.GET.get('text', '')
        
        try:
            if not text:
                return JsonResponse({
                    'is_valid': True,
                    'error_message': '',
                    'character_count': 0,
                    'within_limit': True
                })
            
            is_valid, error_message = TextProcessor.validate_text(text)
            character_count = TextProcessor.get_character_count(text)
            within_limit = TextProcessor.is_within_length_limit(text)
            
            return JsonResponse({
                'is_valid': is_valid,
                'error_message': error_message,
                'character_count': character_count,
                'within_limit': within_limit,
                'max_length': TextProcessor.MAX_TEXT_LENGTH
            })
        except Exception as e:
            logger.error(f"Error in text validation API: {e}")
            return JsonResponse({
                'is_valid': False,
                'error_message': 'Validation service temporarily unavailable.',
                'character_count': len(text) if text else 0,
                'within_limit': False,
                'max_length': TextProcessor.MAX_TEXT_LENGTH
            }, status=500)