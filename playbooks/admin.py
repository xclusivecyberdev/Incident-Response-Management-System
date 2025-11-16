"""
Admin interface for playbooks.
"""
from django.contrib import admin
from .models import (
    Playbook, PlaybookStep, PlaybookExecution,
    StepExecution, PlaybookTemplate
)


class PlaybookStepInline(admin.TabularInline):
    model = PlaybookStep
    extra = 1
    fields = ['step_number', 'name', 'step_type', 'is_automated', 'required']


@admin.register(Playbook)
class PlaybookAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'version', 'is_active', 'is_automated', 'execution_count', 'success_rate']
    list_filter = ['category', 'is_active', 'is_automated', 'requires_approval']
    search_fields = ['name', 'description']
    inlines = [PlaybookStepInline]
    readonly_fields = ['execution_count', 'success_count', 'failure_count', 'created_at', 'updated_at']


@admin.register(PlaybookStep)
class PlaybookStepAdmin(admin.ModelAdmin):
    list_display = ['playbook', 'step_number', 'name', 'step_type', 'is_automated', 'required']
    list_filter = ['step_type', 'is_automated', 'required']
    search_fields = ['name', 'description']


@admin.register(PlaybookExecution)
class PlaybookExecutionAdmin(admin.ModelAdmin):
    list_display = ['incident', 'playbook', 'status', 'started_by', 'started_at', 'completed_at']
    list_filter = ['status', 'requires_approval', 'started_at']
    search_fields = ['incident__incident_id', 'playbook__name']
    readonly_fields = ['created_at']


@admin.register(StepExecution)
class StepExecutionAdmin(admin.ModelAdmin):
    list_display = ['playbook_execution', 'step', 'status', 'executed_by', 'started_at', 'completed_at']
    list_filter = ['status']
    readonly_fields = ['started_at', 'completed_at']


@admin.register(PlaybookTemplate)
class PlaybookTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'scenario', 'is_public', 'usage_count', 'created_at']
    list_filter = ['is_public', 'scenario']
    search_fields = ['name', 'description']
