from io import BytesIO
from pathlib import Path
import logging
import uuid
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db.models import Q
from core.models import ProcessingRecord

logger = logging.getLogger(__name__)


def safe_name(name):
    return Path(name.replace('\\', '/')).name[:255]


def save_image(image, folder):
    buffer = BytesIO()
    image.save(buffer, format='PNG')
    return default_storage.save(f'{folder}/{uuid.uuid4().hex}.png', ContentFile(buffer.getvalue()))


def remove_unreferenced(names):
    for name in set(filter(None, names)):
        if not ProcessingRecord.objects.filter(Q(original_image=name) | Q(result_image=name)).exists():
            try:
                default_storage.delete(name)
            except OSError:
                logger.exception('Could not remove image %s', name)


def create_record(image, result, filename, image_format, **values):
    names = []
    try:
        names.append(save_image(image, 'originals'))
        names.append(save_image(result, 'detections' if values.get('operation') == 'detection' else 'processed'))
        return ProcessingRecord.objects.create(
            original_filename=safe_name(filename), original_format=image_format,
            original_image=names[0], result_image=names[1],
            original_width=image.width, original_height=image.height,
            result_width=result.width, result_height=result.height, **values)
    except Exception:
        remove_unreferenced(names)
        raise
