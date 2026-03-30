from django.contrib import admin
from .models import Student, SATScore


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'first_name', 'last_name', 'email', 'enrollment_date', 'is_active']
    list_filter = ['is_active', 'enrollment_date']
    search_fields = ['student_id', 'first_name', 'last_name', 'email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(SATScore)
class SATScoreAdmin(admin.ModelAdmin):
    list_display = ['student', 'reading_score', 'writing_score', 'math_score', 'total_score', 'risk_level', 'exam_date']
    list_filter = ['risk_level', 'exam_date']
    search_fields = ['student__first_name', 'student__last_name', 'student__student_id']
    readonly_fields = ['total_score', 'risk_level', 'created_at']
    date_hierarchy = 'exam_date'
