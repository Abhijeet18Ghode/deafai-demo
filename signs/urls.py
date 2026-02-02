"""
URL configuration for signs app.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'signs'

urlpatterns = [
    # Main application views
    path('', views.HomeView.as_view(), name='home'),
    path('process-text/', views.ProcessTextView.as_view(), name='process_text'),
    path('validate-text/', views.ValidateTextView.as_view(), name='validate_text'),
    
    # Authentication views
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='signs:login'), name='logout'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
]