from pathlib import Path
import urllib.request
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

MODEL_URL = 'https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt'


class Command(BaseCommand):
    help = 'Download official pretrained YOLOv8n weights and verify initialization.'

    def handle(self, *args, **options):
        target = Path(settings.MODEL_PATH)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix('.download')
        try:
            if not target.exists():
                self.stdout.write(f'Downloading from {MODEL_URL}')
                with urllib.request.urlopen(MODEL_URL, timeout=60) as response, temporary.open('wb') as output:
                    while chunk := response.read(1024 * 1024):
                        output.write(chunk)
                temporary.replace(target)
            from core.services.detector import load_model
            load_model()
        except Exception as exc:
            temporary.unlink(missing_ok=True)
            raise CommandError(f'Model setup failed: {exc}') from exc
        self.stdout.write(self.style.SUCCESS(f'YOLOv8n initialized: {target}'))
