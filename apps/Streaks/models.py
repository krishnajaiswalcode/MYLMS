from django.db import models
from django.conf import settings
from django.utils import timezone
import pytz

class LearningStreak(models.Model):
    """
    Main streak tracking model - Tracks user's current and best streaks
    This is the CORE WOW FEATURE of the application
    """
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                               related_name='learning_streak')
    
    # Streak counters
    current_streak = models.PositiveIntegerField(default=0, 
        help_text="Current consecutive days of learning")
    best_streak = models.PositiveIntegerField(default=0, 
        help_text="Best streak ever achieved")
    
    # Tracking dates
    last_learning_date = models.DateField(null=True, blank=True, 
        help_text="Last date when user completed a lesson")
    streak_started = models.DateField(null=True, blank=True, 
        help_text="Date when current streak started")
    
    # Statistics
    total_learning_days = models.PositiveIntegerField(default=0)
    total_lessons_completed = models.PositiveIntegerField(default=0)
    
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s Streak: {self.current_streak} days"
    
    class Meta:
        ordering = ['-current_streak']
    
    def update_streak(self, learning_date=None):
        """
        Core streak logic: Update streak based on learning activity
        Called when user completes a lesson
        """
        if learning_date is None:
            learning_date = timezone.now().date()
        
        # Convert to IST timezone for consistency
        ist = pytz.timezone('Asia/Kolkata')
        now_ist = timezone.now().astimezone(ist)
        today_ist = now_ist.date()
        
        # If user already learned today, don't update streak
        if self.last_learning_date == today_ist:
            return False
        
        # Check if streak is broken (missed a day)
        if self.last_learning_date:
            days_diff = (today_ist - self.last_learning_date).days
            
            # If user learned yesterday, continue streak
            if days_diff == 1:
                self.current_streak += 1
            # If missed more than one day, reset streak
            elif days_diff > 1:
                # Update best streak before resetting
                if self.current_streak > self.best_streak:
                    self.best_streak = self.current_streak
                # Reset current streak
                self.current_streak = 1
                self.streak_started = today_ist
            # Same day or future date (shouldn't happen)
            else:
                return False
        else:
            # First time learning
            self.current_streak = 1
            self.streak_started = today_ist
        
        # Update tracking fields
        self.last_learning_date = today_ist
        self.total_learning_days += 1
        
        # Update best streak if current is better
        if self.current_streak > self.best_streak:
            self.best_streak = self.current_streak
        
        self.save()
        return True
    
    def get_streak_status(self):
        """
        Get streak status for dashboard display
        Returns: (current_streak, best_streak, is_streak_active_today, message)
        """
        ist = pytz.timezone('Asia/Kolkata')
        now_ist = timezone.now().astimezone(ist)
        today_ist = now_ist.date()
        
        is_streak_active_today = self.last_learning_date == today_ist
        
        if is_streak_active_today:
            message = f"🔥 You're on a {self.current_streak}-day streak! Keep it up!"
        elif self.last_learning_date:
            days_missed = (today_ist - self.last_learning_date).days
            if days_missed == 1:
                message = "⚠️ Complete a lesson today to maintain your streak!"
            else:
                message = "💔 Your streak has been broken. Start a new one today!"
        else:
            message = "🎯 Start your learning streak today!"
        
        return {
            'current_streak': self.current_streak,
            'best_streak': self.best_streak,
            'is_streak_active_today': is_streak_active_today,
            'message': message,
            'last_learning_date': self.last_learning_date,
            'streak_started': self.streak_started,
        }


class DailyCheck(models.Model):
    """
    Daily learning check-in records
    Tracks each day's learning activity for analytics
    """
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                            related_name='daily_checks')
    date = models.DateField()
    lesson_count = models.PositiveIntegerField(default=0)
    total_minutes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.user.username} - {self.date}: {self.lesson_count} lessons"