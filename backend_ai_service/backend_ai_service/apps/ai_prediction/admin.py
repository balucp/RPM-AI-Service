from django.contrib import admin

# Register your models here.

from apps.ai_prediction.models import *  # Import your model

class UserVitalSignsAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'rr', 'hr', 'spo2', 'body_temp', 'datetime', 'created_at')  # Columns to display
    search_fields = ('user_id',)  # Add search functionality by user_id
    list_filter = ('datetime', 'created_at')  # Add filters for these fields

admin.site.register(UserVitalSigns, UserVitalSignsAdmin)


class PredictionOutcomeAdmin(admin.ModelAdmin):
    list_display = ('user_id', 'outcome', 'resolution', 'datetime', 'created_at')  # Columns to display
    search_fields = ('user_id',)  # Add search functionality by user_id
    list_filter = ('datetime', 'created_at')  # Add filters for these fields

admin.site.register(PredictionOutcome, PredictionOutcomeAdmin)