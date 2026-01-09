from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.urls import reverse
from django.utils import timezone
import pytz

class UserManager(BaseUserManager):
    """Custom manager for User model"""
    
    def create_user(self, username, email, password=None, **extra_fields):
        """Create and save a regular user"""
        if not email:
            raise ValueError('Users must have an email address')
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, email, password=None, **extra_fields):
        """Create and save a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(username, email, password, **extra_fields)
    
    def get_by_natural_key(self, username):
        """Get user by natural key (username)"""
        return self.get(**{self.model.USERNAME_FIELD: username})

class User(AbstractUser):
    """Custom User model"""
    
    # Personal info
    bio = models.TextField(max_length=500, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    
    # Learning preferences
    include_weekends = models.BooleanField(default=True, 
        help_text="Include Saturdays and Sundays in streak calculation")
    
    # Statistics
    total_learning_time = models.PositiveIntegerField(default=0, 
        help_text="Total learning time in minutes")
    
    # Timestamps
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)
    
    objects = UserManager()
    
    def __str__(self):
        return self.username
    
    def get_absolute_url(self):
        return reverse('users:profile', kwargs={'username': self.username})
    
    @property
    def is_student(self):
        """Check if user is a student"""
        return not self.is_superuser and not self.is_staff
    
    @property
    def learning_streak(self):
        """Get user's learning streak"""
        return self.learning_streak
    
    def get_today_learning_status(self):
        """Check if user has learned today"""
        from apps.Streaks.models import DailyCheck
        ist = pytz.timezone('Asia/Kolkata')
        today = timezone.now().astimezone(ist).date()
        
        try:
            return DailyCheck.objects.get(user=self, date=today)
        except DailyCheck.DoesNotExist:
            return None
    
    class Meta:
        ordering = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'