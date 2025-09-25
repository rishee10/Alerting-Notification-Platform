
from abc import ABC, abstractmethod
from django.core.mail import send_mail
from django.conf import settings

class NotificationStrategy(ABC):
    @abstractmethod
    def send(self, user, alert, message):
        pass

class InAppNotificationStrategy(NotificationStrategy):
    def send(self, user, alert, message):
        # For in-app, we just log the delivery
        from core.models import NotificationDelivery
        try:
            NotificationDelivery.objects.create(
                user=user,
                alert=alert,
                delivery_type='in_app',
                success=True
            )
            return True
        except Exception:
            return False

class EmailNotificationStrategy(NotificationStrategy):
    def send(self, user, alert, message):
        try:
            send_mail(
                subject=f"Alert: {alert.title}",
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )
            return True
        except Exception:
            return False

class SMSNotificationStrategy(NotificationStrategy):
    def send(self, user, alert, message):
        # Placeholder for SMS integration
        # Would integrate with services like Twilio in real implementation
        return True

class NotificationContext:
    def __init__(self, strategy: NotificationStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: NotificationStrategy):
        self._strategy = strategy

    def send_notification(self, user, alert, message):
        return self._strategy.send(user, alert, message)