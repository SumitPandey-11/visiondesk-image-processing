from pathlib import Path
import warnings
from PIL import Image, ImageOps, UnidentifiedImageError
from django.conf import settings
from django.core.exceptions import ValidationError


def decode_upload(upload):
    """Verify content before decoding; normalize orientation and flatten alpha on white."""
    if not upload or not upload.size:
        raise ValidationError('Choose a non-empty image.')
    if Path(upload.name).suffix.lower() not in {'.jpg', '.jpeg', '.png'}:
        raise ValidationError('Only JPG, JPEG and PNG images are supported.')
    if upload.size > settings.MAX_UPLOAD_BYTES:
        raise ValidationError('Image exceeds the 10 MB upload limit.')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            upload.seek(0)
            with Image.open(upload) as source:
                image_format = source.format
                if image_format not in {'JPEG', 'PNG'}:
                    raise ValidationError('The image content must be JPEG or PNG.')
                if source.width * source.height > settings.MAX_IMAGE_PIXELS:
                    raise ValidationError('Image exceeds the 20 megapixel limit.')
                source.verify()
            upload.seek(0)
            with Image.open(upload) as source:
                source.load()
                image = ImageOps.exif_transpose(source).convert('RGBA')
                background = Image.new('RGBA', image.size, 'white')
                image = Image.alpha_composite(background, image).convert('RGB')
        return image, image_format
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValidationError('The image is corrupted, invalid or too large.') from exc
    finally:
        upload.seek(0)
