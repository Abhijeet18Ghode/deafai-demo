# Design Document: Sign Language Generator

## Overview

The Sign Language Generator is a Django web application that provides text-to-sign conversion functionality for deaf and hard-of-hearing users. The system follows Django's Model-View-Template (MVT) architecture pattern and uses SQLite3 as the default database. The application emphasizes simplicity, accessibility, and ease of deployment suitable for a diploma project.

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
    word = models.CharField(max_length=100, unique=True)
    image = models.ImageField(upload_to='signs/')
    created_at = models.DateTimeField(auto_now_add=True)
```

**Key interfaces**:
- `Sign.objects.get(word__iexact=word)`: Case-insensitive word lookup
- `Sign.get_image_url()`: Returns URL for sign image
- Admin interface for managing signs

### 3. Text Processing Component

**Purpose**: Processes user input and converts to sign representations

**Key functions**:
- `process_text(text)`: Splits text into words and validates input
- `get_signs_for_words(words)`: Retrieves sign objects for word list
- Input validation and sanitization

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
    word = models.CharField(max_length=100, unique=True, db_index=True)
    image = models.ImageField(upload_to='signs/')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['word']
    
    def __str__(self):
        return self.word
    
    def get_image_url(self):
        if self.image:
            return self.image.url
        return '/static/images/placeholder.png'
```

**Database schema considerations**:
- `word` field indexed for fast lookups
- `image` field stores file path, actual images in media directory
- SQLite3 handles all database operations efficiently for small to medium datasets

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
    ├── hello.png
    ├── goodbye.png
    └── thank_you.png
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

### Property 2: Input Validation and Processing
*For any* text input, the system should validate it according to character and length limits, process valid inputs for sign conversion, and provide appropriate error messages for invalid inputs.
**Validates: Requirements 2.2, 2.3, 2.4, 2.5**

### Property 3: Sign Lookup and Display
*For any* word in a text input, the system should either retrieve and display the corresponding sign image from the database or display a placeholder, maintaining the original word order in the output.
**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 4: Data Persistence and Retrieval
*For any* sign stored in the database, the system should persist the word-image association, support case-insensitive lookup, and maintain metadata integrity.
**Validates: Requirements 4.1, 4.3, 4.4**

### Property 5: Session Lifecycle Management
*For any* user session, the system should create secure sessions upon authentication, expire sessions after timeout periods, and properly invalidate sessions upon logout.
**Validates: Requirements 6.1, 6.2, 6.3**

### Property 6: Error Handling and User Feedback
*For any* error condition (system errors, missing images, validation failures), the system should display user-friendly messages, provide appropriate fallbacks, and log errors while maintaining privacy.
**Validates: Requirements 7.1, 7.3, 7.4, 7.5**

### Property 7: Image Format Support
*For any* supported image format (PNG, JPG), the system should successfully store and retrieve sign images without data corruption.
**Validates: Requirements 4.2**

### Property 8: Session Security
*For any* active session, the system should validate session tokens and protect against session hijacking attempts.
**Validates: Requirements 6.5**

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