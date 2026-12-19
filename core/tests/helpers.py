from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings


def upload(name='sample.png', image_format='PNG'):
    image = Image.new('RGB', (80, 60), (80, 120, 160))
    ImageDraw.Draw(image).rectangle((20, 15, 60, 45), fill='white')
    stream = BytesIO()
    image.save(stream, image_format)
    return SimpleUploadedFile(name, stream.getvalue(), content_type='image/' + image_format.lower())


def fake_detection(image, confidence):
    details = [{'id': 1, 'name': 'person', 'confidence': 0.9, 'box': [10, 10, 30, 40]}]
    return image.copy(), details, {'person': 1}, 0.9, 0.02


class MediaTestCase(TestCase):
    def setUp(self):
        self.media = TemporaryDirectory()
        self.settings_override = override_settings(MEDIA_ROOT=self.media.name)
        self.settings_override.enable()
        self.addCleanup(self.media.cleanup)
        self.addCleanup(self.settings_override.disable)


DEFAULTS = {'grayscale': '', 'brightness': 100, 'contrast': 100, 'width': 80,
            'height': 60, 'aspect': '', 'rotation': 0, 'blur': 0, 'edge': ''}
