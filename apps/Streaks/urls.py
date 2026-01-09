from django.urls import path
from . import views

app_name = 'streaks'

urlpatterns = [
    path('dashboard/', views.StreakDashboardView.as_view(), name='dashboard'),
    path('history/', views.StreakHistoryView.as_view(), name='history'),
    path('analytics/', views.streak_analytics_view, name='analytics'),
]