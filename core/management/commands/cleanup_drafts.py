from django.core.management.base import BaseCommand
from core.views import cleanup_drafts


class Command(BaseCommand):
    help = 'Remove drafts older than 24 hours and unreferenced image files.'

    def handle(self, *args, **options):
        cleanup_drafts()
        self.stdout.write('Expired drafts cleaned.')
