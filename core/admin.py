
# Register your models here.
from django.contrib import admin
from .models import Alert, UserAlertStatus, Team, UserProfile, NotificationDelivery

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'team', 'is_admin']
    list_filter = ['is_admin', 'team']
    search_fields = ['user__username']

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['title', 'severity', 'visibility_scope', 'status', 'created_at']
    list_filter = ['severity', 'status', 'visibility_scope', 'created_at']
    search_fields = ['title', 'message']
    filter_horizontal = ['target_teams', 'target_users']

@admin.register(UserAlertStatus)
class UserAlertStatusAdmin(admin.ModelAdmin):
    list_display = ['user', 'alert', 'is_read', 'is_snoozed', 'last_reminder_sent']
    list_filter = ['is_read', 'alert__severity']
    search_fields = ['user__username', 'alert__title']

@admin.register(NotificationDelivery)
class NotificationDeliveryAdmin(admin.ModelAdmin):
    list_display = ['user', 'alert', 'delivery_type', 'delivered_at', 'success']
    list_filter = ['delivery_type', 'success', 'delivered_at']