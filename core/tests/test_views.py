from io import BytesIO
from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from core.validators import decode_upload
from .helpers import MediaTestCase, upload


class PageTests(MediaTestCase):
    def test_dashboard(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['images_processed'], 0)

    def test_detection_page(self):
        self.assertEqual(self.client.get('/detection/').status_code, 200)

    def test_processing_page(self):
        self.assertEqual(self.client.get('/processing/').status_code, 200)

    def test_history_page(self):
        self.assertEqual(self.client.get('/history/').status_code, 200)

    def test_jpg_upload(self):
        self.assertEqual(self.client.post('/processing/upload/', {'image': upload('photo.jpg', 'JPEG')}).status_code, 201)

    def test_png_upload(self):
        self.assertEqual(self.client.post('/processing/upload/', {'image': upload()}).status_code, 201)

    def test_invalid_extension(self):
        self.assertEqual(self.client.post('/processing/upload/', {'image': upload('photo.txt')}).status_code, 400)

    def test_corrupted_image(self):
        file = SimpleUploadedFile('broken.png', b'not a valid image', content_type='image/png')
        self.assertEqual(self.client.post('/processing/upload/', {'image': file}).status_code, 400)

    def test_empty_image(self):
        self.assertEqual(self.client.post('/processing/upload/', {'image': SimpleUploadedFile('empty.png', b'')}).status_code, 400)

    def test_missing_image(self):
        self.assertEqual(self.client.post('/processing/upload/').status_code, 400)

    @override_settings(MAX_UPLOAD_BYTES=10)
    def test_size_limit(self):
        self.assertEqual(self.client.post('/processing/upload/', {'image': upload()}).status_code, 400)

    @override_settings(MAX_IMAGE_PIXELS=10)
    def test_pixel_limit(self):
        self.assertEqual(self.client.post('/processing/upload/', {'image': upload()}).status_code, 400)

    def test_content_format_not_extension(self):
        stream = BytesIO()
        Image.new('RGB', (10, 10)).save(stream, 'GIF')
        with self.assertRaises(ValidationError):
            decode_upload(SimpleUploadedFile('fake.png', stream.getvalue()))

    def test_transparency_flattened(self):
        stream = BytesIO()
        Image.new('RGBA', (10, 10), (0, 0, 0, 0)).save(stream, 'PNG')
        result, _ = decode_upload(SimpleUploadedFile('alpha.png', stream.getvalue()))
        self.assertEqual(result.getpixel((0, 0)), (255, 255, 255))

    def test_exif_orientation(self):
        stream = BytesIO()
        image = Image.new('RGB', (30, 10))
        exif = image.getexif()
        exif[274] = 6
        image.save(stream, 'JPEG', exif=exif)
        result, _ = decode_upload(SimpleUploadedFile('rotated.jpg', stream.getvalue()))
        self.assertEqual(result.size, (10, 30))

    def test_no_remote_interface_assets(self):
        response = self.client.get('/')
        self.assertNotContains(response, 'cdn.tailwindcss.com')
        self.assertNotContains(response, 'googleusercontent.com')
