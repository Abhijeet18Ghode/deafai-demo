from django.contrib import admin
from .models import Sign, OTPVerification


@admin.register(Sign)
class SignAdmin(admin.ModelAdmin):
    list_display = ('display_letter', 'sign_language', 'sign_type', 'image', 'created_at')
    list_filter = ('sign_language', 'sign_type', 'created_at')
    search_fields = ('word',)
    ordering = ('sign_language', 'sign_type', 'word')
    readonly_fields = ('created_at',)
    
    def display_letter(self, obj):
        """Display letter with special handling for space"""
        if obj.word == ' ':
            return 'SPACE'
        return obj.word
    display_letter.short_description = 'Character'
    
    fieldsets = (
        (None, {
            'fields': ('word', 'sign_language', 'sign_type', 'image'),
            'description': 'Add sign language representations for letters, numbers, and special characters.'
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    list_display = ('email', 'purpose', 'otp_code', 'is_verified', 'attempts', 'created_at', 'expires_at')
    list_filter = ('purpose', 'is_verified', 'created_at')
    search_fields = ('email',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'expires_at', 'otp_code')
    
    fieldsets = (
        (None, {
            'fields': ('email', 'purpose', 'otp_code', 'is_verified', 'attempts'),
        }),
        ('Temporary Data', {
            'fields': ('temp_username', 'temp_password'),
            'classes': ('collapse',),
            'description': 'Temporary data stored during registration process.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'expires_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        """Disable manual creation of OTP records"""
        return False
