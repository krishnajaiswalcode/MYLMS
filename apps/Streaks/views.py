from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView
from django.db.models import Count, Sum
from django.utils import timezone
import pytz
from datetime import timedelta

from .models import LearningStreak, DailyCheck
from apps.users.models import User

class StreakDashboardView(LoginRequiredMixin, TemplateView):
    """Main streak dashboard"""
    template_name = 'streaks/streak_dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get user's streak
        streak = get_object_or_404(LearningStreak, user=user)
        streak_status = streak.get_streak_status()
        
        # Get daily check data for chart (last 30 days)
        ist = pytz.timezone('Asia/Kolkata')
        today = timezone.now().astimezone(ist).date()
        thirty_days_ago = today - timedelta(days=30)
        
        daily_data = DailyCheck.objects.filter(
            user=user,
            date__gte=thirty_days_ago
        ).order_by('date')
        
        # Format data for chart
        chart_labels = []
        chart_data = []
        
        for i in range(30):
            date = today - timedelta(days=29 - i)
            chart_labels.append(date.strftime('%b %d'))
            
            try:
                check = daily_data.get(date=date)
                chart_data.append(check.lesson_count)
            except DailyCheck.DoesNotExist:
                chart_data.append(0)
        
        # Get leaderboard (top 10 streaks)
        leaderboard = LearningStreak.objects.filter(
            user__is_staff=False
        ).order_by('-current_streak', '-best_streak')[:10]
        
        # User's rank
        all_streaks = LearningStreak.objects.filter(
            user__is_staff=False
        ).order_by('-current_streak', '-best_streak')
        
        user_rank = None
        for idx, s in enumerate(all_streaks, 1):
            if s.user == user:
                user_rank = idx
                break
        
        context.update({
            'streak_status': streak_status,
            'chart_labels': chart_labels,
            'chart_data': chart_data,
            'leaderboard': leaderboard,
            'user_rank': user_rank,
            'total_users': User.objects.filter(is_staff=False).count(),
        })
        
        return context

class StreakHistoryView(LoginRequiredMixin, ListView):
    """View streak history"""
    model = DailyCheck
    template_name = 'streaks/streak_history.html'
    context_object_name = 'daily_checks'
    paginate_by = 30
    
    def get_queryset(self):
        return DailyCheck.objects.filter(
            user=self.request.user
        ).order_by('-date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Calculate statistics
        total_days = self.get_queryset().count()
        total_lessons = self.get_queryset().aggregate(Sum('lesson_count'))['lesson_count__sum'] or 0
        total_minutes = self.get_queryset().aggregate(Sum('total_minutes'))['total_minutes__sum'] or 0
        
        context.update({
            'total_days': total_days,
            'total_lessons': total_lessons,
            'total_minutes': total_minutes,
            'average_per_day': total_lessons / total_days if total_days > 0 else 0,
        })
        
        return context

@login_required
def streak_analytics_view(request):
    """Advanced streak analytics"""
    user = request.user
    streak = get_object_or_404(LearningStreak, user=user)
    
    # Get all daily checks
    daily_checks = DailyCheck.objects.filter(user=user).order_by('date')
    
    # Calculate longest streak period
    longest_streak_days = 0
    current_streak_days = 0
    streak_start = None
    
    for check in daily_checks:
        if streak_start is None:
            streak_start = check.date
            current_streak_days = 1
        else:
            days_diff = (check.date - streak_start).days
            if days_diff == current_streak_days:
                current_streak_days += 1
            else:
                if current_streak_days > longest_streak_days:
                    longest_streak_days = current_streak_days
                streak_start = check.date
                current_streak_days = 1
    
    # Check current streak
    if current_streak_days > longest_streak_days:
        longest_streak_days = current_streak_days
    
    # Calculate consistency
    total_days = daily_checks.count()
    if total_days > 0:
        first_date = daily_checks.first().date
        last_date = daily_checks.last().date
        total_calendar_days = (last_date - first_date).days + 1
        consistency = (total_days / total_calendar_days * 100) if total_calendar_days > 0 else 0
    else:
        consistency = 0
    
    context = {
        'streak': streak,
        'longest_streak_days': longest_streak_days,
        'consistency': round(consistency, 1),
        'total_learning_days': total_days,
        'daily_checks': daily_checks[:50],  # Last 50 days
    }
    
    return render(request, 'streaks/streak_analytics.html', context)