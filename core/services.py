
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Alert, UserAlertStatus, Team
from .patterns.strategies import NotificationContext, InAppNotificationStrategy
from .patterns.observers import AlertSubject, UserAlertObserver

class AlertService:
    @staticmethod
    def create_alert(created_by, title, message, severity, visibility_scope, 
                    target_teams=None, target_users=None, **kwargs):
        alert = Alert.objects.create(
            created_by=created_by,
            title=title,
            message=message,
            severity=severity,
            visibility_scope=visibility_scope,
            **kwargs
        )
        
        if target_teams:
            alert.target_teams.set(target_teams)
        if target_users:
            alert.target_users.set(target_users)
        
        # Notify observers (users who should receive this alert)
        AlertService._notify_users_for_alert(alert)
        
        return alert

    @staticmethod
    def _notify_users_for_alert(alert):
        subject = AlertSubject()
        users = AlertService._get_target_users_for_alert(alert)
        
        for user in users:
            observer = UserAlertObserver(user)
            subject.attach(observer)
        
        subject.notify(alert)

    @staticmethod
    def _get_target_users_for_alert(alert):
        users = set()
        
        if alert.visibility_scope == 'organization':
            users.update(User.objects.all())
        elif alert.visibility_scope == 'team':
            for team in alert.target_teams.all():
                users.update(team.userprofile_set.values_list('user', flat=True))
        elif alert.visibility_scope == 'user':
            users.update(alert.target_users.all())
        
        return users

class NotificationService:
    def __init__(self):
        self.notification_context = NotificationContext(InAppNotificationStrategy())

    def send_alert_to_user(self, user, alert):
        message = f"""
        Alert: {alert.title}
        Severity: {alert.get_severity_display()}
        Message: {alert.message}
        """
        
        success = self.notification_context.send_notification(user, alert, message)
        
        if success:
            # Update last reminder sent time
            user_alert_status, created = UserAlertStatus.objects.get_or_create(
                user=user,
                alert=alert,
                defaults={'last_reminder_sent': timezone.now()}
            )
            if not created:
                user_alert_status.last_reminder_sent = timezone.now()
                user_alert_status.save()

class ReminderService:
    @staticmethod
    def process_reminders():
        from .patterns.states import UserAlertStateContext
        
        active_alerts = Alert.objects.filter(status='active')
        notifications_sent = 0
        
        for alert in active_alerts:
            if not alert.is_active or not alert.reminders_enabled:
                continue
                
            users = AlertService._get_target_users_for_alert(alert)
            
            for user in users:
                try:
                    user_alert_status = UserAlertStatus.objects.get(user=user, alert=alert)
                    state_context = UserAlertStateContext(user_alert_status)
                    
                    if state_context.should_send_reminder():
                        notification_service = NotificationService()
                        notification_service.send_alert_to_user(user, alert)
                        notifications_sent += 1
                        
                except UserAlertStatus.DoesNotExist:
                    # First time user sees this alert
                    notification_service = NotificationService()
                    notification_service.send_alert_to_user(user, alert)
                    notifications_sent += 1
        
        return notifications_sent