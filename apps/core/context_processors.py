from django.utils import timezone
from .models import SiteSettings

def site_settings(request):
    """Add site settings to all templates"""
    try:
        settings = SiteSettings.get_instance()
    except:
        settings = None
    
    return {
        'site_settings': settings,
        'site_name': settings.site_name if settings else 'MYLMS',
    }

def user_streak(request):
    """Add user streak to all templates"""
    if request.user.is_authenticated:
        try:
            streak = request.user.learning_streak
            return {
                'user_streak': streak,
                'today': timezone.now().date(),
            }
        except:
            return {}
    return {}