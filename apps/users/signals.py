from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings

from apps.Streaks.models import LearningStreak

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_user_streak(sender, instance, created, **kwargs):
    """Create LearningStreak when new user is created"""
    if created:
        LearningStreak.objects.get_or_create(user=instance)