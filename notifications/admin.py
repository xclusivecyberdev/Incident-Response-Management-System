from django.contrib import admin
from .models import NotificationTemplate, Notification, NotificationRule, NotificationLog, RegulatoryNotification

@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'is_active', 'email_enabled', 'sms_enabled']
    list_filter = ['template_type', 'is_active', 'regulatory_required']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['incident', 'subject', 'recipient_email', 'channel', 'status', 'sent_at']
    list_filter = ['channel', 'status', 'priority']
    search_fields = ['subject', 'recipient_email']

@admin.register(NotificationRule)
class NotificationRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'dashboard_type', 'is_active', 'trigger_on_creation', 'trigger_on_status_change']
    list_filter = ['is_active', 'use_email', 'use_sms']

@admin.register(RegulatoryNotification)
class RegulatoryNotificationAdmin(admin.ModelAdmin):
    list_display = ['incident', 'regulation_type', 'authority_name', 'status', 'deadline', 'submitted_at']
    list_filter = ['regulation_type', 'status']
