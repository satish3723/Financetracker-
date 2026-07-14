from django.contrib import admin
from .models import Insight

@admin.register(Insight)
class InsightAdmin(admin.ModelAdmin):
    list_display = ['user', 'insight_type', 'title', 'created_at']
    list_filter = ['insight_type']
    search_fields = ['user__username', 'title']
