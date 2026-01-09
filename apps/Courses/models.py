from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from apps.core.models import TimeStampedModel

class Course(TimeStampedModel):
    """Course model"""
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    
    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                                   related_name='created_courses')
    difficulty = models.CharField(max_length=20, choices=[
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ], default='beginner')
    
    # Settings
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    requires_sequence = models.BooleanField(default=True, 
        help_text="Lessons must be completed in order")
    
    # Ordering
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('courses:course_detail', kwargs={'slug': self.slug})
    
    class Meta:
        ordering = ['order', 'created_at']
    
    @property
    def total_lessons(self):
        return self.lessons.count()
    
    @property
    def total_duration(self):
        """Total duration in minutes"""
        return sum(lesson.duration_minutes for lesson in self.lessons.all())
    
    @property
    def duration_formatted(self):
        """Format duration as hours and minutes"""
        hours = self.total_duration // 60
        minutes = self.total_duration % 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"

class Lesson(TimeStampedModel):
    """Lesson model"""
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200)
    content = models.TextField(help_text="Lesson content (HTML/Markdown supported)")
    video_url = models.URLField(blank=True, null=True, help_text="Optional video URL")
    duration_minutes = models.PositiveIntegerField(default=10, 
        validators=[MinValueValidator(1), MaxValueValidator(180)])
    
    # Ordering
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"
    
    def get_absolute_url(self):
        return reverse('courses:lesson_detail', kwargs={
            'course_slug': self.course.slug,
            'lesson_slug': self.slug
        })
    
    class Meta:
        ordering = ['course', 'order']
        unique_together = ['course', 'slug']
        unique_together = ['course', 'order']
    
    @property
    def next_lesson(self):
        """Get next lesson in sequence"""
        if not self.course.requires_sequence:
            return None
        
        next_lessons = Lesson.objects.filter(
            course=self.course,
            order__gt=self.order
        ).order_by('order')
        
        return next_lessons.first()
    
    @property
    def previous_lesson(self):
        """Get previous lesson in sequence"""
        if not self.course.requires_sequence:
            return None
        
        prev_lessons = Lesson.objects.filter(
            course=self.course,
            order__lt=self.order
        ).order_by('-order')
        
        return prev_lessons.first()
    
    @property
    def is_locked_for_user(self, user):
        """Check if lesson is locked for user (sequential access)"""
        if not self.course.requires_sequence:
            return False
        
        if user.is_authenticated:
            # Check if previous lesson is completed
            if self.previous_lesson:
                return not UserProgress.objects.filter(
                    user=user,
                    lesson=self.previous_lesson
                ).exists()
        return self.order > 1  # First lesson is always unlocked

class UserProgress(TimeStampedModel):
    """Track user progress through lessons"""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                            related_name='progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='progress')
    completed_at = models.DateTimeField(auto_now_add=True)
    time_spent = models.PositiveIntegerField(default=0, 
        help_text="Time spent on lesson in seconds")
    notes = models.TextField(blank=True, help_text="User's notes on the lesson")
    
    class Meta:
        unique_together = ['user', 'lesson']
        verbose_name_plural = "User progress"
    
    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"
    
    def save(self, *args, **kwargs):
        """Override save to update streak when lesson is completed"""
        from apps.Streaks.models import LearningStreak, DailyCheck
        from django.utils import timezone
        import pytz
        
        is_new = self.pk is None
        
        super().save(*args, **kwargs)
        
        if is_new:
            # Update streak
            streak, created = LearningStreak.objects.get_or_create(user=self.user)
            streak.update_streak()
            
            # Update daily check
            ist = pytz.timezone('Asia/Kolkata')
            today = timezone.now().astimezone(ist).date()
            
            daily_check, created = DailyCheck.objects.get_or_create(
                user=self.user,
                date=today,
                defaults={'lesson_count': 1, 'total_minutes': self.time_spent // 60}
            )
            
            if not created:
                daily_check.lesson_count += 1
                daily_check.total_minutes += self.time_spent // 60
                daily_check.save()