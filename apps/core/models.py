from django.db import models

class TimeStampedModel(models.Model):
    """Abstract base model with created and updated timestamps"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True

class SiteSettings(models.Model):
    """Site-wide settings"""
    site_name = models.CharField(max_length=100, default="MYLMS")
    site_description = models.TextField(default="Learn daily, build streaks!")
    maintenance_mode = models.BooleanField(default=False)
    allow_registration = models.BooleanField(default=True)
    
    # Streak settings
    default_include_weekends = models.BooleanField(default=True)
    streak_reset_hour = models.IntegerField(default=0, 
        help_text="Hour in IST when streak resets (0-23)")
    
    def __str__(self):
        return self.site_name
    
    class Meta:
        verbose_name_plural = "Site Settings"
    
    @classmethod
    def get_instance(cls):
        """Get or create single instance"""
        obj, created = cls.objects.get_or_create(id=1)
        return obj