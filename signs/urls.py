"""
URL configuration for signs app.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import otp_views

app_name = 'signs'

urlpatterns = [
    # Main application views
    path('', views.HomeView.as_view(), name='home'),
    path('process-text/', views.ProcessTextView.as_view(), name='process_text'),
    path('validate-text/', views.ValidateTextView.as_view(), name='validate_text'),
    
    # Authentication views
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='signs:login'), name='logout'),
    
    # OTP-based Registration
    path('signup/', otp_views.RegistrationStep1View.as_view(), name='signup'),
    path('signup/verify-otp/', otp_views.RegistrationVerifyOTPView.as_view(), name='registration_verify_otp'),
    path('signup/resend-otp/', otp_views.ResendOTPView.as_view(), name='resend_registration_otp'),
    path('signup/success/', otp_views.RegistrationSuccessView.as_view(), name='registration_success'),
    
    # OTP-based Password Reset
    path('forgot-password/', otp_views.ForgotPasswordView.as_view(), name='forgot_password'),
    path('forgot-password/verify-otp/', otp_views.VerifyResetOTPView.as_view(), name='verify_reset_otp'),
    path('forgot-password/resend-otp/', otp_views.ResendResetOTPView.as_view(), name='resend_reset_otp'),
    path('reset-password/', otp_views.ResetPasswordView.as_view(), name='reset_password'),
]
