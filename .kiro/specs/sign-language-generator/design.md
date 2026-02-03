# Design Document: Multi-Language Sign Language Generator

## Overview

The Sign Language Generator is a Django web application that provides multi-language text-to-sign conversion functionality for deaf and hard-of-hearing users. The system supports American Sign Language (ASL), Indian Sign Language (ISL), and number signs, following Django's Model-View-Template (MVT) architecture pattern with SQLite3 as the default database. The application emphasizes accessibility, multi-language support, and ease of deployment suitable for a diploma project.

## Architecture

The application follows Django's standard MVT architecture with clear separation of concerns:

```mermaid
graph TB
    User[User Browser] --> Django[Django Application]
    Django --> Auth[Authentication System]
    Django --> Views[Views Layer]
    Django --> Models[Models Layer]
    Django --> Templates[Templates Layer]
    Models --> SQLite[(SQLite3 Database)]
    Django --> Static[Static Files/Images]
    
    subgraph "Django Application"
        Auth
        Views
        Models
        Templates
    end
```

**Key architectural decisions:**
- **Django Framework**: Provides robust web framework with built-in authentication
- **SQLite3 Database**: Default Django database, perfect for diploma project deployment
- **Static file serving**: Sign language images served as static files
- **Session-based authentication**: Django's built-in session framework
- **Responsive design**: Bootstrap CSS framework for mobile-friendly interface

## Components and Interfaces

### 1. Authentication Component

**Purpose**: Handles user registration, login, logout, and session management

**Django Components**:
- Uses Django's built-in `User` model
- Django's authentication views and forms
- Session middleware for session management

**Key interfaces**:
- `LoginView`: Handles user authentication
- `SignUpView`: Handles new user registration
- `LogoutView`: Handles session termination
- `@login_required` decorator: Protects authenticated views

### 2. Sign Management Component

**Purpose**: Manages sign language data and retrieval

**Models**:
```python
class Sign(models.Model):
    word = models.CharField(max_length=100, unique=False)  # Changed: no longer unique
    language_type = models.CharField(max_length=10, choices=[('ASL', 'American Sign Language'), ('ISL', 'Indian Sign Language'), ('NUMBER', 'Number Signs')])
    image = models.ImageField(upload_to='signs/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['word', 'language_type']  # Unique combination
        ordering = ['language_type', 'word']
```

**Key interfaces**:
- `Sign.objects.filter(word__iexact=word, language_type=lang)`: Language-specific lookup
- `Sign.get_image_url()`: Returns URL for sign image
- `Sign.get_signs_for_text(text, language_type)`: Multi-language text processing
- Admin interface for managing signs by language type

### 3. Multi-Language Text Processing Component

**Purpose**: Processes user input and converts to sign representations based on selected language

**Key functions**:
- `process_text(text, language_type)`: Validates input and splits into characters/numbers
- `get_signs_for_text(text, language_type)`: Retrieves language-specific sign objects
- `validate_supported_characters(text)`: Checks for letters, numbers, and spaces
- Input validation and sanitization with number support

### 4. Web Interface Component

**Purpose**: Provides user-facing web interface

**Templates**:
- `base.html`: Base template with navigation and styling
- `login.html`: User authentication form
- `signup.html`: User registration form
- `home.html`: Main text input and sign display interface
- `signs_display.html`: Sign results display

**Views**:
- `HomeView`: Main application interface
- `ProcessTextView`: Handles text processing and sign retrieval
- Authentication views (login, signup, logout)

## Data Models

### User Model
Uses Django's built-in `User` model with fields:
- `username`: Unique identifier
- `email`: User email address
- `password`: Hashed password
- `date_joined`: Registration timestamp

### Sign Model
```python
class Sign(models.Model):
    word = models.CharField(max_length=100, db_index=True)  # Letter, number, or special character
    language_type = models.CharField(
        max_length=10, 
        choices=[
            ('ASL', 'American Sign Language'),
            ('ISL', 'Indian Sign Language'), 
            ('NUMBER', 'Number Signs')
        ],
        db_index=True
    )
    image = models.ImageField(upload_to='signs/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['word', 'language_type']
        ordering = ['language_type', 'word']
        indexes = [
            models.Index(fields=['word', 'language_type']),
        ]
    
    def __str__(self):
        if self.word == ' ':
            return f'SPACE ({self.language_type})'
        return f'{self.word} ({self.language_type})'
    
    def get_image_url(self):
        if self.image:
            return self.image.url
        return '/static/images/placeholder.png'
    
    @classmethod
    def get_signs_for_text(cls, text, language_type='ASL'):
        """Convert text to individual character signs for fingerspelling in specified language."""
        signs = []
        for char in text.upper():
            if char.isalpha():
                # Look for letter in specified language
                try:
                    sign = cls.objects.get(word=char, language_type=language_type)
                    signs.append(sign)
                except cls.DoesNotExist:
                    # Create placeholder
                    placeholder_sign = cls(word=char, language_type=language_type, image=None)
                    signs.append(placeholder_sign)
            elif char.isdigit():
                # Look for number sign
                try:
                    sign = cls.objects.get(word=char, language_type='NUMBER')
                    signs.append(sign)
                except cls.DoesNotExist:
                    placeholder_sign = cls(word=char, language_type='NUMBER', image=None)
                    signs.append(placeholder_sign)
            elif char == ' ':
                # Space handling
                try:
                    space_sign = cls.objects.get(word=' ', language_type=language_type)
                    signs.append(space_sign)
                except cls.DoesNotExist:
                    space_sign = cls(word=' ', language_type=language_type, image=None)
                    signs.append(space_sign)
        return signs
```

**Database schema considerations**:
- `word` and `language_type` fields indexed for fast lookups
- `unique_together` constraint ensures no duplicate signs per language
- Support for ASL, ISL, and NUMBER language types
- Efficient querying with composite indexes

## URL Structure

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.HomeView.as_view(), name='home'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('process-text/', views.ProcessTextView.as_view(), name='process_text'),
]
```

## Static Files and Media Handling

**Static files structure**:
```
static/
├── css/
│   └── style.css
├── js/
│   └── main.js
└── images/
    └── placeholder.png
```

**Media files structure**:
```
media/
└── signs/
    ├── ASL/                    # American Sign Language
    │   ├── Sign_language_A.png
    │   ├── Sign_language_B.png
    │   └── ... (A-Z)
    ├── ISL/                    # Indian Sign Language
    │   ├── A.png
    │   ├── B.png
    │   └── ... (A-Z)
    ├── No_Signs/               # Number Signs
    │   ├── Sign_language_0.png
    │   ├── Sign_language_1.png
    │   └── ... (0-10)
    └── signs/                  # SVG versions
        ├── Sign_language_A.svg
        └── ... (A-Z, SPACE)
```

**Configuration**:
- `STATIC_URL = '/static/'`
- `MEDIA_URL = '/media/'`
- `MEDIA_ROOT = BASE_DIR / 'media'`

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Before defining the correctness properties, I need to analyze the acceptance criteria from the requirements document to determine which ones are testable as properties.

### Property 1: User Registration and Authentication
*For any* valid user registration data (username, email, password), the system should create a new user account, allow authentication with those credentials, and reject authentication with incorrect credentials.
**Validates: Requirements 1.2, 1.4, 1.5**

### Property 2: Multi-Language Input Validation and Processing
*For any* text input containing letters and numbers, the system should validate it according to character and length limits, process valid inputs for sign conversion in the selected language (ASL/ISL), handle numbers with number signs, and provide appropriate error messages for invalid inputs.
**Validates: Requirements 2.1, 2.2, 2.3, 3.2, 3.3, 3.4, 3.5, 3.6**

### Property 3: Multi-Language Sign Lookup and Display
*For any* character (letter/number) in a text input, the system should either retrieve and display the corresponding sign image from the database in the selected language or display a placeholder, maintaining the original character order and handling language-specific representations.
**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7**

### Property 4: Multi-Language Data Persistence and Retrieval
*For any* sign stored in the database, the system should persist the character-image-language association, support case-insensitive lookup within language types, and maintain metadata integrity across ASL, ISL, and NUMBER categories.
**Validates: Requirements 5.1, 5.3, 5.4, 5.6**

### Property 5: Language Selection and Session Management
*For any* user session, the system should create secure sessions upon authentication, store language preferences (ASL/ISL), expire sessions after timeout periods, properly invalidate sessions upon logout, and maintain language selection throughout the session.
**Validates: Requirements 7.1, 7.2, 7.3, 7.6, 7.7**

### Property 6: Multi-Language Error Handling and User Feedback
*For any* error condition (system errors, missing images, validation failures, language switching failures), the system should display user-friendly messages, provide appropriate fallbacks, handle language-specific errors, and log errors while maintaining privacy.
**Validates: Requirements 8.1, 8.3, 8.4, 8.5, 8.6, 8.7**

### Property 7: Multi-Format Image Support
*For any* supported image format (PNG, JPG, SVG) across different sign languages, the system should successfully store and retrieve sign images without data corruption, maintaining format integrity across ASL, ISL, and number signs.
**Validates: Requirements 5.2**

### Property 8: Session Security with Language Preferences
*For any* active session, the system should validate session tokens, protect against session hijacking attempts, and securely maintain language preferences without exposing them to security vulnerabilities.
**Validates: Requirements 7.5**

### Property 9: Language Switching Consistency
*For any* language switch operation (ASL ↔ ISL), the system should maintain text input, re-process all characters with the new language, update all displayed signs consistently, and handle cases where signs don't exist in the target language.
**Validates: Requirements 2.5, 4.7**

### Property 10: Number Sign Integration
*For any* numeric input (0-9), the system should correctly identify numbers, retrieve appropriate number sign representations, display them consistently with letter signs, and handle missing number signs gracefully.
**Validates: Requirements 3.4, 4.3, 8.7**

## Error Handling

The application implements comprehensive error handling at multiple levels:

### Database Errors
- **Connection failures**: Graceful degradation with user notification
- **Query failures**: Fallback to placeholder content
- **Data integrity issues**: Validation at model level

### File System Errors
- **Missing sign images**: Automatic placeholder image display
- **Upload failures**: Clear error messages with retry options
- **Permission issues**: Administrative notifications

### User Input Errors
- **Invalid characters**: Real-time validation feedback
- **Length violations**: Character count display and warnings
- **Empty submissions**: Form state preservation with guidance

### Authentication Errors
- **Invalid credentials**: Secure error messages without user enumeration
- **Session expiry**: Automatic redirect with context preservation
- **Permission denied**: Clear access level explanations

## Testing Strategy

The application uses a dual testing approach combining unit tests and property-based tests for comprehensive coverage.

### Unit Testing Approach
Unit tests focus on specific examples, edge cases, and integration points:

- **Authentication flows**: Login, registration, logout scenarios
- **Form validation**: Specific invalid input cases
- **Template rendering**: Correct context data and HTML structure
- **Model operations**: CRUD operations and constraints
- **View responses**: HTTP status codes and redirects

### Property-Based Testing Approach
Property tests verify universal properties across all inputs using Django's testing framework with the `hypothesis` library:

- **Minimum 100 iterations** per property test for thorough coverage
- **Random data generation** for usernames, passwords, text inputs, and sign data
- **Comprehensive input space coverage** including edge cases and boundary conditions

**Property Test Configuration:**
```python
from hypothesis import given, strategies as st
from hypothesis.extra.django import TestCase

class SignLanguagePropertyTests(TestCase):
    @given(st.text(min_size=1, max_size=100))
    def test_text_processing_property(self, text_input):
        # Test Property 2: Input Validation and Processing
        # Feature: sign-language-generator, Property 2: Input validation and processing
        pass
```

**Test Tags Format:**
Each property test includes a comment tag: **Feature: sign-language-generator, Property {number}: {property_text}**

### Integration Testing
- **End-to-end user flows**: Registration → Login → Text processing → Sign display
- **Database integration**: Model operations with actual SQLite3 database
- **Static file serving**: Image upload and retrieval workflows
- **Session management**: Authentication state across requests

### Test Data Management
- **Fixtures**: Sample sign data for consistent testing
- **Factory classes**: Dynamic test data generation
- **Database isolation**: Each test uses clean database state
- **Media cleanup**: Automatic cleanup of test image uploads

The testing strategy ensures both specific functionality (unit tests) and general correctness (property tests) while maintaining fast execution suitable for development workflows.