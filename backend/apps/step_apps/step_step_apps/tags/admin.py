from django.contrib import admin
from .models import Tag, TaskTag

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(TaskTag)
class TaskTagAdmin(admin.ModelAdmin):
    list_display = ('task', 'tag', 'created_at')
    list_filter = ('tag',)
    search_fields = ('task__title', 'tag__name')