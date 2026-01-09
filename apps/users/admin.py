from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
from .forms import CustomUserCreationForm, CustomUserChangeForm

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = User
    
    list_display = ('username', 'email', 'is_staff', 'is_student', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'include_weekends')
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('email', 'bio', 'profile_picture')}),
        ('Learning Preferences', {'fields': ('include_weekends',)}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'include_weekends'),
        }),
    )
    
    search_fields = ('username', 'email')
    ordering = ('-date_joined',)
    
    def is_student(self, obj):
        return obj.is_student
    is_student.boolean = True
    is_student.short_description = 'Student'

admin.site.register(User, CustomUserAdmin)