
from django.core.management.base import BaseCommand
from core.services import ReminderService
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Send reminder notifications for active alerts'

    def handle(self, *args, **options):
        self.stdout.write('Starting reminder processing...')
        
        try:
            notifications_sent = ReminderService.process_reminders()
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully sent {notifications_sent} reminders'
                )
            )
            logger.info(f"Sent {notifications_sent} reminder notifications")
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error processing reminders: {str(e)}')
            )
            logger.error(f"Error processing reminders: {str(e)}")