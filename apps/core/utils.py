import pytz
from datetime import datetime, timedelta
from django.utils import timezone

def get_ist_time():
    """Get current time in IST"""
    ist = pytz.timezone('Asia/Kolkata')
    return timezone.now().astimezone(ist)

def get_ist_date():
    """Get current date in IST"""
    return get_ist_time().date()

def is_weekend_optional(user):
    """Check if weekends are optional for user"""
    if hasattr(user, 'include_weekends'):
        return not user.include_weekends
    return False

def should_count_today(user):
    """
    Check if today should count for streak based on user preferences
    """
    ist_date = get_ist_date()
    weekday = ist_date.weekday()  # Monday=0, Sunday=6
    
    # Check if it's weekend (Saturday=5, Sunday=6)
    if weekday >= 5:
        return not is_weekend_optional(user)
    
    return True