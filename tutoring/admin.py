from django.contrib import admin
from .models import Tutor, TutoringAssignment, TutoringSession


@admin.register(Tutor)
class TutorAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialization', 'is_active']
    list_filter = ['is_active', 'specialization']
    search_fields = ['user__first_name', 'user__last_name', 'specialization']


@admin.register(TutoringAssignment)
class TutoringAssignmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'tutor', 'start_date', 'end_date', 'is_active']
    list_filter = ['is_active', 'start_date']
    search_fields = ['student__first_name', 'student__last_name', 'tutor__user__first_name', 'tutor__user__last_name']
    readonly_fields = ['created_at']
    date_hierarchy = 'start_date'


@admin.register(TutoringSession)
class TutoringSessionAdmin(admin.ModelAdmin):
    list_display = ['assignment', 'session_date', 'duration_minutes', 'topic']
    list_filter = ['session_date']
    search_fields = ['assignment__student__first_name', 'assignment__student__last_name', 'topic']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'session_date'
