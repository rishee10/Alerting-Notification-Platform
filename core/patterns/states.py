
from abc import ABC, abstractmethod
from django.utils import timezone

class AlertState(ABC):
    @abstractmethod
    def handle_reminder(self, user_alert_status):
        pass

    @abstractmethod
    def can_snooze(self):
        pass

class ActiveState(AlertState):
    def handle_reminder(self, user_alert_status):
        if user_alert_status.should_remind:
            return True
        return False

    def can_snooze(self):
        return True

class SnoozedState(AlertState):
    def handle_reminder(self, user_alert_status):
        # Check if snooze period has expired
        if user_alert_status.snoozed_until and user_alert_status.snoozed_until <= timezone.now():
            # Transition back to active state
            user_alert_status.snoozed_until = None
            user_alert_status.save()
            return True
        return False

    def can_snooze(self):
        return False

class ReadState(AlertState):
    def handle_reminder(self, user_alert_status):
        return False

    def can_snooze(self):
        return False

class UserAlertStateContext:
    def __init__(self, user_alert_status):
        self.user_alert_status = user_alert_status
        self._state = self._get_state()

    def _get_state(self):
        if self.user_alert_status.is_read:
            return ReadState()
        elif self.user_alert_status.is_snoozed:
            return SnoozedState()
        else:
            return ActiveState()

    def should_send_reminder(self):
        return self._state.handle_reminder(self.user_alert_status)

    def can_snooze(self):
        return self._state.can_snooze()