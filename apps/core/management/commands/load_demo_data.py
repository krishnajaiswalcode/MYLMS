from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.Courses.models import Course, Lesson
from apps.Streaks.models import LearningStreak
import random
from datetime import datetime, timedelta

User = get_user_model()

class Command(BaseCommand):
    help = 'Load demo data for MYLMS'
    
    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Loading demo data...'))
        
        # Create demo users
        self.create_demo_users()
        
        # Create demo courses
        self.create_demo_courses()
        
        # Create demo streaks
        self.create_demo_streaks()
        
        self.stdout.write(self.style.SUCCESS('Demo data loaded successfully!'))
    
    def create_demo_users(self):
        """Create demo users"""
        users_data = [
            {
                'username': 'demo',
                'email': 'demo@mylms.com',
                'password': 'demo123',
                'bio': 'Demo user for testing MYLMS features',
                'include_weekends': True
            },
            {
                'username': 'alice',
                'email': 'alice@mylms.com',
                'password': 'alice123',
                'bio': 'Full-stack developer learning Python',
                'include_weekends': False
            },
            {
                'username': 'bob',
                'email': 'bob@mylms.com',
                'password': 'bob123',
                'bio': 'Data science enthusiast',
                'include_weekends': True
            },
            {
                'username': 'charlie',
                'email': 'charlie@mylms.com',
                'password': 'charlie123',
                'bio': 'Web development beginner',
                'include_weekends': True
            }
        ]
        
        for user_data in users_data:
            if not User.objects.filter(username=user_data['username']).exists():
                user = User.objects.create_user(
                    username=user_data['username'],
                    email=user_data['email'],
                    password=user_data['password'],
                    bio=user_data['bio'],
                    include_weekends=user_data['include_weekends']
                )
                self.stdout.write(f"Created user: {user.username}")
    
    def create_demo_courses(self):
        """Create demo courses with lessons"""
        courses_data = [
            {
                'title': 'Python Programming Fundamentals',
                'slug': 'python-fundamentals',
                'description': 'Learn Python from scratch with hands-on exercises',
                'short_description': 'Master Python basics in 30 days',
                'difficulty': 'beginner',
                'is_featured': True,
                'lessons': [
                    {
                        'title': 'Introduction to Python',
                        'slug': 'introduction',
                        'content': 'Python is a high-level programming language...',
                        'duration_minutes': 15,
                        'order': 1
                    },
                    {
                        'title': 'Variables and Data Types',
                        'slug': 'variables',
                        'content': 'Learn about strings, integers, floats, and booleans...',
                        'duration_minutes': 20,
                        'order': 2
                    },
                    {
                        'title': 'Control Flow',
                        'slug': 'control-flow',
                        'content': 'If statements, loops, and conditional logic...',
                        'duration_minutes': 25,
                        'order': 3
                    },
                    {
                        'title': 'Functions',
                        'slug': 'functions',
                        'content': 'Creating and using functions in Python...',
                        'duration_minutes': 30,
                        'order': 4
                    },
                    {
                        'title': 'Lists and Dictionaries',
                        'slug': 'lists-dictionaries',
                        'content': 'Working with collections in Python...',
                        'duration_minutes': 25,
                        'order': 5
                    }
                ]
            },
            {
                'title': 'Web Development with Django',
                'slug': 'django-web-dev',
                'description': 'Build web applications using Django framework',
                'short_description': 'Create full-stack web apps',
                'difficulty': 'intermediate',
                'is_featured': True,
                'lessons': [
                    {
                        'title': 'Introduction to Django',
                        'slug': 'django-intro',
                        'content': 'What is Django and why use it...',
                        'duration_minutes': 20,
                        'order': 1
                    },
                    {
                        'title': 'Models and Databases',
                        'slug': 'models',
                        'content': 'Creating database models in Django...',
                        'duration_minutes': 30,
                        'order': 2
                    },
                    {
                        'title': 'Views and Templates',
                        'slug': 'views-templates',
                        'content': 'Handling requests and rendering templates...',
                        'duration_minutes': 25,
                        'order': 3
                    },
                    {
                        'title': 'Forms and Validation',
                        'slug': 'forms',
                        'content': 'Creating and validating forms in Django...',
                        'duration_minutes': 30,
                        'order': 4
                    },
                    {
                        'title': 'Authentication',
                        'slug': 'authentication',
                        'content': 'User authentication and authorization...',
                        'duration_minutes': 35,
                        'order': 5
                    }
                ]
            },
            {
                'title': 'Data Science with Python',
                'slug': 'data-science',
                'description': 'Learn data analysis and visualization',
                'short_description': 'Data science fundamentals',
                'difficulty': 'intermediate',
                'is_featured': False,
                'lessons': [
                    {
                        'title': 'Introduction to Data Science',
                        'slug': 'ds-intro',
                        'content': 'What is data science and its applications...',
                        'duration_minutes': 20,
                        'order': 1
                    },
                    {
                        'title': 'NumPy Fundamentals',
                        'slug': 'numpy',
                        'content': 'Numerical computing with NumPy...',
                        'duration_minutes': 30,
                        'order': 2
                    },
                    {
                        'title': 'Pandas DataFrames',
                        'slug': 'pandas',
                        'content': 'Data manipulation with Pandas...',
                        'duration_minutes': 35,
                        'order': 3
                    },
                    {
                        'title': 'Data Visualization',
                        'slug': 'visualization',
                        'content': 'Creating charts with Matplotlib and Seaborn...',
                        'duration_minutes': 30,
                        'order': 4
                    },
                    {
                        'title': 'Basic Statistics',
                        'slug': 'statistics',
                        'content': 'Statistical analysis for data science...',
                        'duration_minutes': 25,
                        'order': 5
                    }
                ]
            }
        ]
        
        admin_user = User.objects.filter(is_superuser=True).first()
        
        for course_data in courses_data:
            if not Course.objects.filter(slug=course_data['slug']).exists():
                course = Course.objects.create(
                    title=course_data['title'],
                    slug=course_data['slug'],
                    description=course_data['description'],
                    short_description=course_data['short_description'],
                    difficulty=course_data['difficulty'],
                    is_featured=course_data['is_featured'],
                    created_by=admin_user
                )
                
                for lesson_data in course_data['lessons']:
                    Lesson.objects.create(
                        course=course,
                        title=lesson_data['title'],
                        slug=lesson_data['slug'],
                        content=lesson_data['content'],
                        duration_minutes=lesson_data['duration_minutes'],
                        order=lesson_data['order']
                    )
                
                self.stdout.write(f"Created course: {course.title} with {len(course_data['lessons'])} lessons")
    
    def create_demo_streaks(self):
        """Create demo streak data for users"""
        users = User.objects.filter(is_staff=False)
        
        for user in users:
            streak, created = LearningStreak.objects.get_or_create(user=user)
            
            # Set random streak data for demo
            if created:
                streak.current_streak = random.randint(1, 30)
                streak.best_streak = random.randint(streak.current_streak, 60)
                streak.total_learning_days = random.randint(10, 100)
                streak.total_lessons_completed = random.randint(20, 200)
                
                # Set last learning date to recent past
                days_ago = random.randint(0, 2)
                streak.last_learning_date = datetime.now().date() - timedelta(days=days_ago)
                
                if days_ago == 0:
                    streak.streak_started = datetime.now().date() - timedelta(days=streak.current_streak - 1)
                else:
                    streak.streak_started = datetime.now().date() - timedelta(days=streak.current_streak + days_ago)
                
                streak.save()
                self.stdout.write(f"Created streak for {user.username}: {streak.current_streak} days")