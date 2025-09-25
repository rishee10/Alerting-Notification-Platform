
from abc import ABC, abstractmethod
from django.contrib.auth.models import User

class AlertObserver(ABC):
    @abstractmethod
    def update(self, alert):
        pass

class UserAlertObserver(AlertObserver):
    def __init__(self, user):
        self.user = user

    def update(self, alert):
        # Create or update user alert status when alert is created/modified
        from core.models import UserAlertStatus
        UserAlertStatus.objects.get_or_create(
            user=self.user,
            alert=alert,
            defaults={'is_read': False}
        )

class AlertSubject:
    def __init__(self):
        self._observers = []

    def attach(self, observer: AlertObserver):
        self._observers.append(observer)

    def detach(self, observer: AlertObserver):
        self._observers.remove(observer)

    def notify(self, alert):
        for observer in self._observers:
            observer.update(alert)