from django.db import models

from django.contrib.auth.models import User
from django.utils import timezone
from enum import Enum
import uuid

class SeverityLevel(models.TextChoices):
    INFO = 'info', 'Info'
    WARNING = 'warning', 'Warning'
    CRITICAL = 'critical', 'Critical'

class DeliveryType(models.TextChoices):
    IN_APP = 'in_app', 'In-App'

class AlertStatus(models.TextChoices):
    ACTIVE = 'active', 'Active'
    EXPIRED = 'expired', 'Expired'
    ARCHIVED = 'archived', 'Archived'

class Team(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, blank=True)
    is_admin = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.team.name if self.team else 'No Team'}"

class Alert(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=SeverityLevel.choices)
    delivery_type = models.CharField(max_length=10, choices=DeliveryType.choices, default=DeliveryType.IN_APP)
    
    # Visibility configuration
    visibility_scope = models.CharField(max_length=20, choices=[
        ('organization', 'Entire Organization'),
        ('team', 'Specific Teams'),
        ('user', 'Specific Users')
    ])
    target_teams = models.ManyToManyField(Team, blank=True)
    target_users = models.ManyToManyField(User, blank=True)
    
    # Timing configuration
    start_time = models.DateTimeField(default=timezone.now)
    expiry_time = models.DateTimeField(null=True, blank=True)
    reminder_frequency = models.DurationField(default=timezone.timedelta(hours=2))
    reminders_enabled = models.BooleanField(default=True)
    
    # Status
    status = models.CharField(max_length=10, choices=AlertStatus.choices, default=AlertStatus.ACTIVE)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_alerts')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['status', 'start_time', 'expiry_time']),
            models.Index(fields=['visibility_scope']),
        ]

    def __str__(self):
        return f"{self.title} ({self.severity})"

    @property
    def is_active(self):
        now = timezone.now()
        if self.status != AlertStatus.ACTIVE:
            return False
        if self.start_time > now:
            return False
        if self.expiry_time and self.expiry_time < now:
            return False
        return True

class UserAlertStatus(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE)
    
    # State management
    is_read = models.BooleanField(default=False)
    snoozed_until = models.DateTimeField(null=True, blank=True)
    last_reminder_sent = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'alert']
        indexes = [
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['snoozed_until']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.alert.title}"

    @property
    def is_snoozed(self):
        if not self.snoozed_until:
            return False
        return self.snoozed_until > timezone.now()

    @property
    def should_remind(self):
        if not self.alert.reminders_enabled:
            return False
        if self.is_read or self.is_snoozed:
            return False
        if not self.alert.is_active:
            return False
        
        if not self.last_reminder_sent:
            return True
            
        next_reminder_time = self.last_reminder_sent + self.alert.reminder_frequency
        return timezone.now() >= next_reminder_time

class NotificationDelivery(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE)
    delivery_type = models.CharField(max_length=10, choices=DeliveryType.choices)
    delivered_at = models.DateTimeField(auto_now_add=True)
    success = models.BooleanField(default=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'delivered_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.alert.title} - {self.delivered_at}"