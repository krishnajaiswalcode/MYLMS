from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.CourseListView.as_view(), name='course_list'),
    path('<slug:slug>/', views.CourseDetailView.as_view(), name='course_detail'),
    path('<slug:course_slug>/lesson/<slug:lesson_slug>/', 
         views.lesson_detail_view, name='lesson_detail'),
    path('progress/', views.progress_view, name='progress'),
]