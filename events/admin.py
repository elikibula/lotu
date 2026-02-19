from django.contrib import admin
from .models import Event

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'start', 'end', 'location', 'all_day', 'created_at']
    list_filter = ['start', 'all_day']
    search_fields = ['title', 'description', 'location']
    date_hierarchy = 'start'
    # Optional: make fields editable inline
    readonly_fields = ['created_at']


