from django.contrib import admin
from .models import ExportJob


@admin.register(ExportJob)
class ExportJobAdmin(admin.ModelAdmin):
	list_display = ('id', 'job_type', 'status', 'created_by', 'created_at', 'finished_at')
	list_filter = ('job_type', 'status', 'created_at')
	readonly_fields = ('created_at', 'updated_at', 'started_at', 'finished_at')
	search_fields = ('id', 'message')
	ordering = ('-created_at',)
