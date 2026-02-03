"""
Views for OTP-based authentication (registration and password reset).
"""
import logging
from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.contrib import messages
from django.db import transaction
from django import forms
from .models import OTPVerification
from .email_service import EmailService

logger = logging.getLogger(__name__)


class RegistrationStep1Form(forms.Form):
    """Form for initial registration (username, email, password)."""
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose a username'
        }),
        help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email'
        }),
        help_text='Required. We will send you a verification code.'
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password'
        }),
        help_text='Your password must contain at least 8 characters.'
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        }),
        help_text='Enter the same password as before, for verification.'
    )
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('This username is already taken.')
        return username
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Passwords do not match.')
        
        if password1 and len(password1) < 8:
            raise forms.ValidationError('Password must be at least 8 characters long.')
        
        return cleaned_data


class OTPVerificationForm(forms.Form):
    """Form for OTP verification."""
    otp_code = forms.CharField(
        max_length=6,
        min_length=6,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control text-center',
            'placeholder': '000000',
            'maxlength': '6',
            'pattern': '[0-9]{6}',
            'inputmode': 'numeric'
        }),
        help_text='Enter the 6-digit code sent to your email.'
    )
    
    def clean_otp_code(self):
        otp_code = self.cleaned_data.get('otp_code')
        if not otp_code.isdigit():
            raise forms.ValidationError('OTP must contain only digits.')
        return otp_code


class ForgotPasswordForm(forms.Form):
    """Form for requesting password reset."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your registered email'
        }),
        help_text='Enter the email address associated with your account.'
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise forms.ValidationError('No account found with this email address.')
        return email


class ResetPasswordForm(forms.Form):
    """Form for setting new password after OTP verification."""
    password1 = forms.CharField(
        label='New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new password'
        }),
        help_text='Your password must contain at least 8 characters.'
    )
    password2 = forms.CharField(
        label='Confirm New Password',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm new password'
        }),
        help_text='Enter the same password as before, for verification.'
    )
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Passwords do not match.')
        
        if password1 and len(password1) < 8:
            raise forms.ValidationError('Password must be at least 8 characters long.')
        
        return cleaned_data


class RegistrationStep1View(View):
    """Step 1: Collect user details and send OTP."""
    template_name = 'registration/signup_step1.html'
    
    def get(self, request):
        form = RegistrationStep1Form()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = RegistrationStep1Form(request.POST)
        
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password1']
            
            try:
                # Hash the password before storing
                hashed_password = make_password(password)
                
                # Create OTP
                otp = OTPVerification.create_otp(
                    email=email,
                    purpose='registration',
                    username=username,
                    password=hashed_password
                )
                
                # Send OTP email
                if EmailService.send_otp_email(email, otp.otp_code, 'registration'):
                    # Store email in session for next step
                    request.session['registration_email'] = email
                    messages.success(request, f'Verification code sent to {email}. Please check your inbox.')
                    return redirect('signs:registration_verify_otp')
                else:
                    messages.error(request, 'Failed to send verification email. Please try again.')
                    logger.error(f"Failed to send OTP email to {email}")
            
            except Exception as e:
                logger.error(f"Error during registration step 1: {e}")
                messages.error(request, 'An error occurred. Please try again.')
        
        return render(request, self.template_name, {'form': form})


class RegistrationVerifyOTPView(View):
    """Step 2: Verify OTP and complete registration."""
    template_name = 'registration/signup_verify_otp.html'
    
    def get(self, request):
        email = request.session.get('registration_email')
        if not email:
            messages.error(request, 'Session expired. Please start registration again.')
            return redirect('signs:signup')
        
        form = OTPVerificationForm()
        return render(request, self.template_name, {
            'form': form,
            'email': email
        })
    
    def post(self, request):
        email = request.session.get('registration_email')
        if not email:
            messages.error(request, 'Session expired. Please start registration again.')
            return redirect('signs:signup')
        
        form = OTPVerificationForm(request.POST)
        
        if form.is_valid():
            otp_code = form.cleaned_data['otp_code']
            
            try:
                # Get the latest OTP for this email
                otp = OTPVerification.objects.filter(
                    email=email,
                    purpose='registration',
                    is_verified=False
                ).order_by('-created_at').first()
                
                if not otp:
                    messages.error(request, 'No valid OTP found. Please request a new one.')
                    return redirect('signs:signup')
                
                # Verify OTP
                is_valid, message = otp.verify_otp(otp_code)
                
                if is_valid:
                    # Create user account
                    with transaction.atomic():
                        user = User.objects.create(
                            username=otp.temp_username,
                            email=otp.email,
                            password=otp.temp_password
                        )
                        
                        # Send welcome email
                        EmailService.send_welcome_email(user.email, user.username)
                        
                        # Clear session
                        del request.session['registration_email']
                        
                        # Store success flag for redirect
                        request.session['registration_success'] = True
                        request.session['registered_username'] = user.username
                        
                        messages.success(request, 'Account created successfully! Redirecting to login...')
                        logger.info(f"User registered successfully: {user.username}")
                        return redirect('signs:registration_success')
                else:
                    messages.error(request, message)
            
            except Exception as e:
                logger.error(f"Error during OTP verification: {e}")
                messages.error(request, 'An error occurred. Please try again.')
        
        return render(request, self.template_name, {
            'form': form,
            'email': email
        })


class ResendOTPView(View):
    """Resend OTP for registration."""
    
    def post(self, request):
        email = request.session.get('registration_email')
        if not email:
            messages.error(request, 'Session expired. Please start registration again.')
            return redirect('signs:signup')
        
        try:
            # Get the original registration data
            old_otp = OTPVerification.objects.filter(
                email=email,
                purpose='registration'
            ).order_by('-created_at').first()
            
            if old_otp:
                # Create new OTP with same data
                new_otp = OTPVerification.create_otp(
                    email=email,
                    purpose='registration',
                    username=old_otp.temp_username,
                    password=old_otp.temp_password
                )
                
                # Send new OTP
                if EmailService.send_otp_email(email, new_otp.otp_code, 'registration'):
                    messages.success(request, 'New verification code sent to your email.')
                else:
                    messages.error(request, 'Failed to send verification email. Please try again.')
            else:
                messages.error(request, 'Registration data not found. Please start again.')
                return redirect('signs:signup')
        
        except Exception as e:
            logger.error(f"Error resending OTP: {e}")
            messages.error(request, 'An error occurred. Please try again.')
        
        return redirect('signs:registration_verify_otp')


class RegistrationSuccessView(View):
    """Success page after registration with auto-redirect to login."""
    template_name = 'registration/registration_success.html'
    
    def get(self, request):
        # Check if user just registered
        if not request.session.get('registration_success'):
            return redirect('signs:login')
        
        username = request.session.get('registered_username', 'User')
        
        # Clear session flags
        del request.session['registration_success']
        if 'registered_username' in request.session:
            del request.session['registered_username']
        
        return render(request, self.template_name, {
            'username': username
        })


class ForgotPasswordView(View):
    """Step 1: Request password reset OTP."""
    template_name = 'registration/forgot_password.html'
    
    def get(self, request):
        form = ForgotPasswordForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        form = ForgotPasswordForm(request.POST)
        
        if form.is_valid():
            email = form.cleaned_data['email']
            
            try:
                # Create OTP for password reset
                otp = OTPVerification.create_otp(
                    email=email,
                    purpose='password_reset'
                )
                
                # Send OTP email
                if EmailService.send_otp_email(email, otp.otp_code, 'password_reset'):
                    # Store email in session
                    request.session['reset_email'] = email
                    messages.success(request, f'Password reset code sent to {email}.')
                    return redirect('signs:verify_reset_otp')
                else:
                    messages.error(request, 'Failed to send reset code. Please try again.')
            
            except Exception as e:
                logger.error(f"Error during password reset request: {e}")
                messages.error(request, 'An error occurred. Please try again.')
        
        return render(request, self.template_name, {'form': form})


class VerifyResetOTPView(View):
    """Step 2: Verify OTP for password reset."""
    template_name = 'registration/verify_reset_otp.html'
    
    def get(self, request):
        email = request.session.get('reset_email')
        if not email:
            messages.error(request, 'Session expired. Please start password reset again.')
            return redirect('signs:forgot_password')
        
        form = OTPVerificationForm()
        return render(request, self.template_name, {
            'form': form,
            'email': email
        })
    
    def post(self, request):
        email = request.session.get('reset_email')
        if not email:
            messages.error(request, 'Session expired. Please start password reset again.')
            return redirect('signs:forgot_password')
        
        form = OTPVerificationForm(request.POST)
        
        if form.is_valid():
            otp_code = form.cleaned_data['otp_code']
            
            try:
                # Get the latest OTP
                otp = OTPVerification.objects.filter(
                    email=email,
                    purpose='password_reset',
                    is_verified=False
                ).order_by('-created_at').first()
                
                if not otp:
                    messages.error(request, 'No valid OTP found. Please request a new one.')
                    return redirect('signs:forgot_password')
                
                # Verify OTP
                is_valid, message = otp.verify_otp(otp_code)
                
                if is_valid:
                    # Store verified flag in session
                    request.session['otp_verified'] = True
                    messages.success(request, 'Code verified! Please set your new password.')
                    return redirect('signs:reset_password')
                else:
                    messages.error(request, message)
            
            except Exception as e:
                logger.error(f"Error during reset OTP verification: {e}")
                messages.error(request, 'An error occurred. Please try again.')
        
        return render(request, self.template_name, {
            'form': form,
            'email': email
        })


class ResendResetOTPView(View):
    """Resend OTP for password reset."""
    
    def post(self, request):
        email = request.session.get('reset_email')
        if not email:
            messages.error(request, 'Session expired. Please start password reset again.')
            return redirect('signs:forgot_password')
        
        try:
            # Create new OTP
            new_otp = OTPVerification.create_otp(
                email=email,
                purpose='password_reset'
            )
            
            # Send new OTP
            if EmailService.send_otp_email(email, new_otp.otp_code, 'password_reset'):
                messages.success(request, 'New reset code sent to your email.')
            else:
                messages.error(request, 'Failed to send reset code. Please try again.')
        
        except Exception as e:
            logger.error(f"Error resending reset OTP: {e}")
            messages.error(request, 'An error occurred. Please try again.')
        
        return redirect('signs:verify_reset_otp')


class ResetPasswordView(View):
    """Step 3: Set new password after OTP verification."""
    template_name = 'registration/reset_password.html'
    
    def get(self, request):
        email = request.session.get('reset_email')
        otp_verified = request.session.get('otp_verified', False)
        
        if not email or not otp_verified:
            messages.error(request, 'Please verify your email first.')
            return redirect('signs:forgot_password')
        
        form = ResetPasswordForm()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        email = request.session.get('reset_email')
        otp_verified = request.session.get('otp_verified', False)
        
        if not email or not otp_verified:
            messages.error(request, 'Please verify your email first.')
            return redirect('signs:forgot_password')
        
        form = ResetPasswordForm(request.POST)
        
        if form.is_valid():
            password = form.cleaned_data['password1']
            
            try:
                # Get user and update password
                user = User.objects.get(email=email)
                user.set_password(password)
                user.save()
                
                # Send confirmation email
                EmailService.send_password_reset_confirmation(user.email, user.username)
                
                # Clear session
                del request.session['reset_email']
                del request.session['otp_verified']
                
                messages.success(request, 'Password reset successfully! You can now log in with your new password.')
                logger.info(f"Password reset successfully for user: {user.username}")
                return redirect('signs:login')
            
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
                return redirect('signs:forgot_password')
            except Exception as e:
                logger.error(f"Error during password reset: {e}")
                messages.error(request, 'An error occurred. Please try again.')
        
        return render(request, self.template_name, {'form': form})
