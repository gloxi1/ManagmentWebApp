from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'assignee', 'created_by', 'status', 'priority', 'deadline', 'created_at')
    list_filter = ('status', 'priority')
    search_fields = ('title', 'description', 'assignee__username')
    date_hierarchy = 'created_at'