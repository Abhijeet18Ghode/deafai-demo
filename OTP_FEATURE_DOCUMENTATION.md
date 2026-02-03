# OTP-Based Authentication Feature Documentation

## Overview

The Sign Language Generator now includes a complete OTP (One-Time Password) based authentication system for:
1. **User Registration** - Email verification before account creation
2. **Password Reset** - Secure password recovery via email

## Features Implemented

### ✅ Registration Flow with OTP
1. User enters username, email, and password
2. System sends 6-digit OTP to email
3. User verifies OTP
4. Account is created in database
5. Welcome email sent
6. User can login

### ✅ Password Reset Flow with OTP
1. User enters registered email
2. System sends 6-digit OTP to email
3. User verifies OTP
4. User sets new password
5. Password updated in database
6. Confirmation email sent
7. User can login with new password

## Technical Implementation

### 1. Database Model

**OTPVerification Model** (`signs/models.py`):
```python
class OTPVerification(models.Model):
    email = models.EmailField(db_index=True)
    otp_code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20)  # 'registration' or 'password_reset'
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()  # 10 minutes validity
    is_verified = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)  # Max 5 attempts
    temp_username = models.CharField(max_length=150)  # For registration
    temp_password = models.CharField(max_length=255)  # Hashed password
```

### 2. Email Service

**EmailService Class** (`signs/email_service.py`):
- `send_otp_email()` - Sends OTP code
- `send_welcome_email()` - Sends welcome message after registration
- `send_password_reset_confirmation()` - Confirms password reset

**SMTP Configuration** (`settings.py`):
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.googlemail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'wmy1619@gmail.com'
EMAIL_HOST_PASSWORD = 'zrqi yhqo yjti xdsg'
DEFAULT_FROM_EMAIL = 'Sign Language Generator <wmy1619@gmail.com>'
```

### 3. Views

**Registration Views** (`signs/otp_views.py`):
- `RegistrationStep1View` - Collect user details, send OTP
- `RegistrationVerifyOTPView` - Verify OTP, create account
- `ResendOTPView` - Resend OTP if needed

**Password Reset Views** (`signs/otp_views.py`):
- `ForgotPasswordView` - Request password reset
- `VerifyResetOTPView` - Verify reset OTP
- `ResetPasswordView` - Set new password
- `ResendResetOTPView` - Resend reset OTP

### 4. URL Routes

**Authentication URLs** (`signs/urls.py`):
```python
# Registration
path('signup/', RegistrationStep1View.as_view(), name='signup')
path('signup/verify-otp/', RegistrationVerifyOTPView.as_view(), name='registration_verify_otp')
path('signup/resend-otp/', ResendOTPView.as_view(), name='resend_registration_otp')

# Password Reset
path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password')
path('forgot-password/verify-otp/', VerifyResetOTPView.as_view(), name='verify_reset_otp')
path('forgot-password/resend-otp/', ResendResetOTPView.as_view(), name='resend_reset_otp')
path('reset-password/', ResetPasswordView.as_view(), name='reset_password')
```

### 5. Templates

**Registration Templates**:
- `templates/registration/signup_step1.html` - Initial registration form
- `templates/registration/signup_verify_otp.html` - OTP verification

**Password Reset Templates**:
- `templates/registration/forgot_password.html` - Request reset
- `templates/registration/verify_reset_otp.html` - Verify OTP
- `templates/registration/reset_password.html` - Set new password

**Style Includes**:
- `templates/registration/signup_styles.html` - Glassmorphism styles
- `templates/registration/login_styles.html` - Login page styles

## User Flows

### Registration Flow

```
1. User visits /signup/
   ↓
2. Fills username, email, password
   ↓
3. Clicks "Send Verification Code"
   ↓
4. System:
   - Validates input
   - Hashes password
   - Generates 6-digit OTP
   - Stores in OTPVerification table
   - Sends email with OTP
   ↓
5. User redirected to /signup/verify-otp/
   ↓
6. User enters 6-digit code
   ↓
7. System:
   - Verifies OTP
   - Creates User account
   - Sends welcome email
   - Redirects to login
   ↓
8. User can login
```

### Password Reset Flow

```
1. User clicks "Forgot Password" on login page
   ↓
2. Visits /forgot-password/
   ↓
3. Enters registered email
   ↓
4. System:
   - Validates email exists
   - Generates 6-digit OTP
   - Stores in OTPVerification table
   - Sends email with OTP
   ↓
5. User redirected to /forgot-password/verify-otp/
   ↓
6. User enters 6-digit code
   ↓
7. System verifies OTP
   ↓
8. User redirected to /reset-password/
   ↓
9. User enters new password (twice)
   ↓
10. System:
    - Updates user password
    - Sends confirmation email
    - Redirects to login
    ↓
11. User can login with new password
```

## Security Features

### 1. OTP Security
- ✅ 6-digit random code
- ✅ 10-minute expiration
- ✅ Maximum 5 verification attempts
- ✅ One-time use (marked as verified after use)
- ✅ Old OTPs invalidated when new one requested

### 2. Password Security
- ✅ Passwords hashed using Django's default hasher (PBKDF2)
- ✅ Minimum 8 characters required
- ✅ Password confirmation required
- ✅ Stored securely in database

### 3. Email Security
- ✅ TLS encryption for SMTP
- ✅ Secure email delivery
- ✅ No sensitive data in email body

### 4. Session Security
- ✅ Email stored in session during verification
- ✅ Session cleared after completion
- ✅ Session timeout protection

## Testing the Feature

### Test Registration

1. **Navigate to Signup**:
   ```
   http://127.0.0.1:8000/signup/
   ```

2. **Fill the form**:
   - Username: testuser
   - Email: your-email@gmail.com
   - Password: testpass123
   - Confirm Password: testpass123

3. **Check your email** for the 6-digit OTP

4. **Enter OTP** on verification page

5. **Account created** - You'll be redirected to login

### Test Password Reset

1. **Navigate to Login**:
   ```
   http://127.0.0.1:8000/login/
   ```

2. **Click "Forgot Password"**

3. **Enter registered email**

4. **Check your email** for the 6-digit OTP

5. **Enter OTP** on verification page

6. **Set new password**

7. **Login with new password**

## Email Templates

### Registration OTP Email
```
Subject: Verify Your Email - Sign Language Generator

Hello!

Thank you for registering with Sign Language Generator.

Your verification code is: 123456

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email.

Best regards,
Sign Language Generator Team
```

### Password Reset OTP Email
```
Subject: Password Reset Code - Sign Language Generator

Hello!

You requested to reset your password for Sign Language Generator.

Your password reset code is: 123456

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email.

Best regards,
Sign Language Generator Team
```

### Welcome Email
```
Subject: Welcome to Sign Language Generator!

Hello {username}!

Welcome to Sign Language Generator!

Your account has been successfully created.

Features you can explore:
- Convert text to American Sign Language (ASL)
- Learn sign language alphabet
- Practice with interactive visualizations

Thank you for joining our community!

Best regards,
Sign Language Generator Team
```

## Error Handling

### Registration Errors
- ✅ Username already exists
- ✅ Email already registered
- ✅ Passwords don't match
- ✅ Password too short
- ✅ Invalid OTP code
- ✅ Expired OTP
- ✅ Too many attempts
- ✅ Email sending failure

### Password Reset Errors
- ✅ Email not registered
- ✅ Invalid OTP code
- ✅ Expired OTP
- ✅ Too many attempts
- ✅ Passwords don't match
- ✅ Password too short
- ✅ Session expired

## Database Cleanup

The system includes automatic cleanup of expired OTPs:

```python
# Clean up OTPs older than 24 hours
OTPVerification.cleanup_expired()
```

You can run this periodically using Django management command or cron job.

## Logging

All OTP operations are logged:
- OTP creation
- OTP verification attempts
- Email sending status
- User registration
- Password resets

Logs are stored in:
- `logs/django.log` - General logs
- `logs/django_errors.log` - Error logs

## Configuration

### Change OTP Expiration Time

Edit `signs/models.py`:
```python
expires_at = timezone.now() + timedelta(minutes=10)  # Change 10 to desired minutes
```

### Change Maximum Attempts

Edit `signs/models.py` in `verify_otp()` method:
```python
if self.attempts > 5:  # Change 5 to desired attempts
```

### Change Email Settings

Edit `sign_language_generator/settings.py`:
```python
EMAIL_HOST = 'smtp.googlemail.com'  # Your SMTP host
EMAIL_PORT = 587  # Your SMTP port
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

## Troubleshooting

### Email Not Sending

1. **Check SMTP credentials**:
   - Verify EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in settings.py
   - For Gmail, use App Password (not regular password)

2. **Check firewall**:
   - Ensure port 587 is not blocked

3. **Check logs**:
   ```
   tail -f logs/django_errors.log
   ```

### OTP Not Working

1. **Check expiration**:
   - OTP expires in 10 minutes
   - Request new OTP if expired

2. **Check attempts**:
   - Maximum 5 attempts allowed
   - Request new OTP if exceeded

3. **Check database**:
   ```python
   python manage.py shell
   from signs.models import OTPVerification
   OTPVerification.objects.all()
   ```

### Session Issues

1. **Clear browser cookies**
2. **Restart Django server**
3. **Check session settings** in settings.py

## API Endpoints

All endpoints use POST method with CSRF protection:

### Registration
- `POST /signup/` - Submit registration form
- `POST /signup/verify-otp/` - Verify OTP
- `POST /signup/resend-otp/` - Resend OTP

### Password Reset
- `POST /forgot-password/` - Request reset
- `POST /forgot-password/verify-otp/` - Verify OTP
- `POST /forgot-password/resend-otp/` - Resend OTP
- `POST /reset-password/` - Set new password

## Future Enhancements

Potential improvements:
1. SMS OTP option
2. Two-factor authentication (2FA)
3. Social login (Google, Facebook)
4. Email verification reminder
5. Rate limiting for OTP requests
6. Captcha for bot protection
7. Password strength meter
8. Account recovery questions

## Summary

The OTP-based authentication system provides:
- ✅ Secure email verification
- ✅ Password reset functionality
- ✅ Professional email notifications
- ✅ Glassmorphism UI design
- ✅ Mobile-responsive templates
- ✅ Comprehensive error handling
- ✅ Security best practices
- ✅ Logging and monitoring

The system is production-ready and follows Django best practices for security and user experience.
