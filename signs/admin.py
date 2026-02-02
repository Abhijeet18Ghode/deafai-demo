from django.contrib import admin
from .models import Sign


@admin.register(Sign)
class SignAdmin(admin.ModelAdmin):
    list_display = ('display_letter', 'image', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('word',)
    ordering = ('word',)
    readonly_fields = ('created_at',)
    
    def display_letter(self, obj):
        """Display letter with special handling for space"""
        if obj.word == ' ':
            return 'SPACE'
        return obj.word
    display_letter.short_description = 'Letter'
    
    fieldsets = (
        (None, {
            'fields': ('word', 'image'),
            'description': 'Add fingerspelling signs for individual letters (A-Z) and space character.'
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
