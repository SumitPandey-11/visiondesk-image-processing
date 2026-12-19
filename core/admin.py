from django.contrib import admin
from .models import ProcessingRecord


@admin.register(ProcessingRecord)
class ProcessingRecordAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'operation', 'status', 'object_count', 'created_at')
    list_filter = ('status', 'operation')
    search_fields = ('original_filename',)
