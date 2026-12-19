import math
import time
import cv2
import numpy as np
from PIL import Image
from django.conf import settings
from django.core.exceptions import ValidationError


def process_image(original, parameters):
    """Apply grayscale, brightness, contrast, resize, rotation, blur, then Canny."""
    started = time.perf_counter()
    pixels = np.asarray(original.convert('RGB')).copy()
    p = parameters
    if p['grayscale']:
        pixels = cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY)
    pixels = np.clip(pixels.astype(np.float32) * p['brightness'] / 100, 0, 255)
    pixels = np.clip((pixels - 127.5) * p['contrast'] / 100 + 127.5, 0, 255).astype(np.uint8)
    width, height = p['width'], p['height']
    if p['aspect']:
        height = max(1, round(width * original.height / original.width))
    angle = math.radians(p['rotation'])
    out_w = math.ceil(abs(width * math.cos(angle)) + abs(height * math.sin(angle)))
    out_h = math.ceil(abs(width * math.sin(angle)) + abs(height * math.cos(angle)))
    if max(width * height, out_w * out_h) > settings.MAX_IMAGE_PIXELS:
        raise ValidationError('Resized or rotated output exceeds 20 megapixels.')
    interpolation = cv2.INTER_AREA if width < original.width else cv2.INTER_CUBIC
    pixels = cv2.resize(pixels, (width, height), interpolation=interpolation)
    result = Image.fromarray(pixels).rotate(-p['rotation'], expand=True, resample=Image.Resampling.BICUBIC, fillcolor='white')
    pixels = np.asarray(result).copy()
    if p['blur']:
        kernel = 2 * p['blur'] + 1
        pixels = cv2.GaussianBlur(pixels, (kernel, kernel), 0)
    if p['edge']:
        if pixels.ndim == 3:
            pixels = cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY)
        pixels = cv2.Canny(pixels, settings.CANNY_LOW, settings.CANNY_HIGH)
    return Image.fromarray(pixels), time.perf_counter() - started
