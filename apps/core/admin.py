from django.contrib import admin
from .models import SiteSettings

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'maintenance_mode', 'allow_registration']
    fieldsets = [
        ('General', {
            'fields': ['site_name', 'site_description']
        }),
        ('Features', {
            'fields': ['maintenance_mode', 'allow_registration']
        }),
        ('Streak Settings', {
            'fields': ['default_include_weekends', 'streak_reset_hour']
        }),
    ]
    
    def has_add_permission(self, request):
        """Allow only one instance"""
        return not SiteSettings.objects.exists()