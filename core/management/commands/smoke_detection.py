import json
from pathlib import Path
from PIL import Image, ImageChops
from django.core.management.base import BaseCommand, CommandError
from core.services.detector import detect_image


class Command(BaseCommand):
    help = 'Run real CPU inference on a local image without creating history records.'

    def add_arguments(self, parser):
        parser.add_argument('image')
        parser.add_argument('--output', default='.tmp/smoke-result.png')

    def handle(self, *args, **options):
        try:
            with Image.open(options['image']) as source:
                image = source.convert('RGB')
            result, details, counts, average, duration = detect_image(image, .5)
            output = Path(options['output'])
            output.parent.mkdir(parents=True, exist_ok=True)
            result.save(output)
            changed = ImageChops.difference(image, result).getbbox() is not None
            if details and not changed:
                raise CommandError('Detections exist but annotation did not change pixels.')
            self.stdout.write(json.dumps({'objects': len(details), 'categories': counts,
                'average_confidence': average, 'duration_seconds': duration,
                'annotation_changes_pixels': changed, 'output': str(output)}))
        except (OSError, ValueError) as exc:
            raise CommandError(str(exc)) from exc
