from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import DetailView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy

from .forms import CustomUserCreationForm, LoginForm, ProfileUpdateForm
from .models import User
from apps.Courses.models import Course, UserProgress, Lesson

def register_view(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('users:dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('users:dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('users:login')

@login_required
def dashboard_view(request):
    """User dashboard view"""
    from apps.Streaks.models import LearningStreak
    from apps.Courses.models import Course, UserProgress
    
    # Get or create user's streak
    streak, created = LearningStreak.objects.get_or_create(user=request.user)
    streak_status = streak.get_streak_status()
    
    # Get user's progress
    completed_lessons = UserProgress.objects.filter(user=request.user).count()
    total_lessons = Lesson.objects.count()
    progress_percentage = (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0
    
    # Get recommended courses
    recommended_courses = Course.objects.filter(is_published=True)[:3]
    
    # Check if streak is at risk
    is_streak_at_risk = not streak_status['is_streak_active_today']
    
    context = {
        'streak_status': streak_status,
        'progress_percentage': progress_percentage,
        'completed_lessons': completed_lessons,
        'total_lessons': total_lessons,
        'recommended_courses': recommended_courses,
        'is_streak_at_risk': is_streak_at_risk,
    }
    
    return render(request, 'users/dashboard.html', context)

class ProfileView(LoginRequiredMixin, DetailView):
    """User profile view"""
    model = User
    template_name = 'users/profile.html'
    context_object_name = 'profile_user'
    
    def get_object(self):
        return get_object_or_404(User, username=self.kwargs.get('username'))

class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Profile update view"""
    model = User
    form_class = ProfileUpdateForm
    template_name = 'users/profile_update.html'
    
    def get_success_url(self):
        return reverse_lazy('users:profile', kwargs={'username': self.request.user.username})
    
    def test_func(self):
        user = self.get_object()
        return self.request.user == user
    
    def form_valid(self, form):
        messages.success(self.request, 'Profile updated successfully!')
        return super().form_valid(form)