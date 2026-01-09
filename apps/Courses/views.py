from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q

from .models import Course, Lesson, UserProgress

class CourseListView(ListView):
    """List all published courses"""
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'
    
    def get_queryset(self):
        return Course.objects.filter(is_published=True).order_by('order')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add featured courses
        context['featured_courses'] = Course.objects.filter(
            is_published=True, 
            is_featured=True
        )[:3]
        return context

class CourseDetailView(LoginRequiredMixin, DetailView):
    """Course detail view"""
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object
        
        # Get lessons
        lessons = course.lessons.all().order_by('order')
        
        # Get user progress
        user_progress = {}
        if self.request.user.is_authenticated:
            progress = UserProgress.objects.filter(
                user=self.request.user,
                lesson__course=course
            ).values_list('lesson_id', flat=True)
            user_progress = set(progress)
        
        # Check which lessons are completed
        for lesson in lessons:
            lesson.is_completed = lesson.id in user_progress
            lesson.is_locked = lesson.is_locked_for_user(self.request.user)
        
        context['lessons'] = lessons
        context['completed_count'] = len(user_progress)
        context['total_lessons'] = course.total_lessons
        context['progress_percentage'] = (len(user_progress) / course.total_lessons * 100) if course.total_lessons > 0 else 0
        
        return context

@login_required
def lesson_detail_view(request, course_slug, lesson_slug):
    """Lesson detail view with completion tracking"""
    course = get_object_or_404(Course, slug=course_slug, is_published=True)
    lesson = get_object_or_404(Lesson, course=course, slug=lesson_slug)
    
    # Check if lesson is locked (sequential access)
    if lesson.is_locked_for_user(request.user):
        messages.warning(request, "Complete the previous lesson first!")
        return redirect('courses:course_detail', slug=course_slug)
    
    # Get next and previous lessons
    next_lesson = lesson.next_lesson
    previous_lesson = lesson.previous_lesson
    
    # Check if already completed
    is_completed = UserProgress.objects.filter(
        user=request.user,
        lesson=lesson
    ).exists()
    
    # Handle lesson completion
    if request.method == 'POST' and 'complete' in request.POST:
        if not is_completed:
            # Mark as completed
            time_spent = int(request.POST.get('time_spent', 300))  # Default 5 minutes
            UserProgress.objects.create(
                user=request.user,
                lesson=lesson,
                time_spent=time_spent
            )
            messages.success(request, "Lesson completed! Your streak has been updated.")
            is_completed = True
            
            # Redirect to next lesson if exists
            if next_lesson:
                return redirect('courses:lesson_detail', 
                              course_slug=course_slug, 
                              lesson_slug=next_lesson.slug)
    
    context = {
        'course': course,
        'lesson': lesson,
        'next_lesson': next_lesson,
        'previous_lesson': previous_lesson,
        'is_completed': is_completed,
    }
    
    return render(request, 'courses/lesson_detail.html', context)

@login_required
def progress_view(request):
    """User's learning progress"""
    # Get all courses with progress
    courses = Course.objects.filter(is_published=True)
    
    progress_data = []
    for course in courses:
        total_lessons = course.total_lessons
        completed_lessons = UserProgress.objects.filter(
            user=request.user,
            lesson__course=course
        ).count()
        
        if total_lessons > 0:
            percentage = (completed_lessons / total_lessons) * 100
        else:
            percentage = 0
        
        progress_data.append({
            'course': course,
            'completed': completed_lessons,
            'total': total_lessons,
            'percentage': percentage,
        })
    
    # Sort by percentage (descending)
    progress_data.sort(key=lambda x: x['percentage'], reverse=True)
    
    context = {
        'progress_data': progress_data,
        'total_completed': UserProgress.objects.filter(user=request.user).count(),
        'total_lessons': Lesson.objects.count(),
    }
    
    return render(request, 'courses/progress.html', context)