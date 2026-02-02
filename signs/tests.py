from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User

# Create your tests here.

class BasicSetupTest(TestCase):
    """Test basic Django project setup and configuration."""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_login_page_loads(self):
        """Test that the login page loads correctly."""
        response = self.client.get(reverse('signs:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Login')
    
    def test_signup_page_loads(self):
        """Test that the signup page loads correctly."""
        response = self.client.get(reverse('signs:signup'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign Up')
    
    def test_home_requires_login(self):
        """Test that home page requires authentication."""
        response = self.client.get(reverse('signs:home'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_authenticated_home_access(self):
        """Test that authenticated users can access home page."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('signs:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign Language Generator')


class AuthenticationTest(TestCase):
    """Test authentication functionality."""
    
    def setUp(self):
        self.client = Client()
    
    def test_user_registration_with_email(self):
        """Test user registration with email field."""
        response = self.client.post(reverse('signs:signup'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'complexpass123',
            'password2': 'complexpass123'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after successful registration
        
        # Check user was created with email
        user = User.objects.get(username='newuser')
        self.assertEqual(user.email, 'newuser@example.com')
    
    def test_user_registration_validation(self):
        """Test user registration form validation."""
        # Test password mismatch
        response = self.client.post(reverse('signs:signup'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'complexpass123',
            'password2': 'differentpass123'
        })
        self.assertEqual(response.status_code, 200)  # Stay on form page
        self.assertContains(response, 'password')  # Error message should contain 'password'
    
    def test_user_login_success(self):
        """Test successful user login."""
        # Create a user first
        User.objects.create_user(username='testuser', password='testpass123')
        
        response = self.client.post(reverse('signs:login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after successful login
    
    def test_user_login_failure(self):
        """Test failed user login with incorrect credentials."""
        response = self.client.post(reverse('signs:login'), {
            'username': 'nonexistent',
            'password': 'wrongpass'
        })
        self.assertEqual(response.status_code, 200)  # Stay on login page
        self.assertContains(response, 'Login')  # Should still show login form
    
    def test_user_logout(self):
        """Test user logout functionality."""
        # Create and login user
        user = User.objects.create_user(username='testuser', password='testpass123')
        self.client.login(username='testuser', password='testpass123')
        
        # Test logout (Django's LogoutView expects POST by default)
        response = self.client.post(reverse('signs:logout'))
        self.assertEqual(response.status_code, 302)  # Redirect after logout
        
        # Test that user can no longer access protected pages
        response = self.client.get(reverse('signs:home'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

from .utils import TextProcessor
from .services import SignLookupService
from .models import Sign
from django.core.files.uploadedfile import SimpleUploadedFile
import tempfile
import os


class TextProcessorTest(TestCase):
    """Test text processing utilities."""
    
    def test_validate_text_success(self):
        """Test successful text validation."""
        valid_text = "Hello world! How are you?"
        is_valid, error = TextProcessor.validate_text(valid_text)
        self.assertTrue(is_valid)
        self.assertEqual(error, "")
    
    def test_validate_text_empty(self):
        """Test validation of empty text."""
        is_valid, error = TextProcessor.validate_text("")
        self.assertFalse(is_valid)
        self.assertIn("empty", error.lower())
    
    def test_validate_text_too_long(self):
        """Test validation of text exceeding length limit."""
        long_text = "a" * (TextProcessor.MAX_TEXT_LENGTH + 1)
        is_valid, error = TextProcessor.validate_text(long_text)
        self.assertFalse(is_valid)
        self.assertIn("maximum length", error)
    
    def test_validate_text_invalid_characters(self):
        """Test validation of text with unsupported characters."""
        invalid_text = "Hello @#$%^&*() world"
        is_valid, error = TextProcessor.validate_text(invalid_text)
        self.assertFalse(is_valid)
        self.assertIn("unsupported characters", error)
    
    def test_sanitize_text(self):
        """Test text sanitization."""
        messy_text = "  Hello    world  "
        sanitized = TextProcessor.sanitize_text(messy_text)
        self.assertEqual(sanitized, "Hello world")
    
    def test_split_into_words(self):
        """Test word splitting functionality."""
        text = "Hello world test"
        words = TextProcessor.split_into_words(text)
        self.assertEqual(words, ["Hello", "world", "test"])
    
    def test_process_text_complete_pipeline(self):
        """Test complete text processing pipeline."""
        text = "Hello world!"
        is_valid, words, error = TextProcessor.process_text(text)
        self.assertTrue(is_valid)
        self.assertEqual(words, ["Hello", "world!"])
        self.assertEqual(error, "")
    
    def test_character_count(self):
        """Test character counting."""
        text = "Hello"
        count = TextProcessor.get_character_count(text)
        self.assertEqual(count, 5)
    
    def test_length_limit_check(self):
        """Test length limit checking."""
        short_text = "Hello"
        long_text = "a" * (TextProcessor.MAX_TEXT_LENGTH + 1)
        
        self.assertTrue(TextProcessor.is_within_length_limit(short_text))
        self.assertFalse(TextProcessor.is_within_length_limit(long_text))


class SignLookupServiceTest(TestCase):
    """Test sign lookup service functionality."""
    
    def setUp(self):
        """Set up test data."""
        # Create a test sign with image
        self.sign_with_image = Sign.objects.create(
            word="hello",
            image=SimpleUploadedFile("hello.png", b"fake image content", content_type="image/png")
        )
        
        # Create a test sign without image
        self.sign_without_image = Sign.objects.create(
            word="world"
        )
    
    def test_lookup_sign_found(self):
        """Test successful sign lookup."""
        sign = SignLookupService.lookup_sign("hello")
        self.assertIsNotNone(sign)
        self.assertEqual(sign.word, "hello")
    
    def test_lookup_sign_case_insensitive(self):
        """Test case-insensitive sign lookup."""
        sign = SignLookupService.lookup_sign("HELLO")
        self.assertIsNotNone(sign)
        self.assertEqual(sign.word, "hello")
    
    def test_lookup_sign_not_found(self):
        """Test lookup of non-existent sign."""
        sign = SignLookupService.lookup_sign("nonexistent")
        self.assertIsNone(sign)
    
    def test_lookup_signs_multiple(self):
        """Test lookup of multiple signs."""
        words = ["hello", "world", "nonexistent"]
        results = SignLookupService.lookup_signs(words)
        
        self.assertEqual(len(results), 3)
        self.assertTrue(results[0]['sign_found'])  # hello
        self.assertTrue(results[1]['sign_found'])  # world
        self.assertFalse(results[2]['sign_found'])  # nonexistent
    
    def test_get_signs_for_text_statistics(self):
        """Test sign lookup with statistics."""
        words = ["hello", "world", "nonexistent"]
        result = SignLookupService.get_signs_for_text(words)
        
        self.assertEqual(result['total_words'], 3)
        self.assertEqual(result['found_signs'], 2)
        self.assertEqual(result['missing_signs'], 1)
        self.assertAlmostEqual(result['success_rate'], 66.7, places=1)
    
    def test_check_sign_availability(self):
        """Test sign availability checking."""
        words = ["hello", "world", "nonexistent"]
        availability = SignLookupService.check_sign_availability(words)
        
        self.assertTrue(availability["hello"])  # Has image
        self.assertFalse(availability["world"])  # No image
        self.assertFalse(availability["nonexistent"])  # Doesn't exist
    
    def test_get_placeholder_data(self):
        """Test placeholder data generation."""
        placeholder = SignLookupService.get_placeholder_data("missing")
        
        self.assertEqual(placeholder['word'], "missing")
        self.assertFalse(placeholder['sign_found'])
        self.assertEqual(placeholder['image_url'], SignLookupService.PLACEHOLDER_IMAGE_URL)
        self.assertTrue(placeholder['is_placeholder'])
    
    def test_bulk_lookup_exists(self):
        """Test bulk existence checking."""
        words = ["hello", "world", "nonexistent"]
        exists = SignLookupService.bulk_lookup_exists(words)
        
        self.assertTrue(exists["hello"])
        self.assertTrue(exists["world"])
        self.assertFalse(exists["nonexistent"])


class ProcessTextViewTest(TestCase):
    """Test the ProcessTextView functionality."""
    
    def setUp(self):
        """Set up test user and sign data."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        
        # Create test sign
        self.sign = Sign.objects.create(
            word="hello",
            image=SimpleUploadedFile("hello.png", b"fake image content", content_type="image/png")
        )
    
    def test_process_text_view_get(self):
        """Test ProcessTextView with GET request."""
        response = self.client.get(reverse('signs:process_text'), {'text': 'hello world'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'hello')
        self.assertIn('signs_data', response.context)
    
    def test_process_text_view_post(self):
        """Test ProcessTextView with POST request."""
        response = self.client.post(reverse('signs:process_text'), {'text': 'hello world'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'hello')
    
    def test_process_text_view_invalid_input(self):
        """Test ProcessTextView with invalid input."""
        response = self.client.get(reverse('signs:process_text'), {'text': '@#$%^&*()'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['processing_successful'])
        self.assertIsNotNone(response.context['error_message'])
    
    def test_process_text_view_empty_input(self):
        """Test ProcessTextView with empty input."""
        response = self.client.get(reverse('signs:process_text'))
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['processing_successful'])
    
    def test_validate_text_view(self):
        """Test ValidateTextView API endpoint."""
        response = self.client.get(reverse('signs:validate_text'), {'text': 'hello world'})
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertTrue(data['is_valid'])
        self.assertEqual(data['character_count'], 11)
        self.assertTrue(data['within_limit'])