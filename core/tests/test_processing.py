import numpy as np
from PIL import Image
from django.test import Client
from core.models import ProcessingRecord
from .helpers import DEFAULTS, MediaTestCase, upload


class ProcessingTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        self.record_id = self.client.post('/processing/upload/', {'image': upload()}).json()['id']

    def apply(self, **values):
        return self.client.post(f'/processing/{self.record_id}/apply/', DEFAULTS | values)

    def result(self):
        record = ProcessingRecord.objects.get(pk=self.record_id)
        with Image.open(record.result_image.path) as image:
            return np.asarray(image).copy()

    def test_grayscale(self):
        self.assertEqual(self.apply(grayscale='true').status_code, 200)
        self.assertEqual(self.result().ndim, 2)

    def test_brightness(self):
        original = self.result().mean()
        self.apply(brightness=50)
        self.assertLess(self.result().mean(), original)

    def test_contrast(self):
        self.apply(contrast=0)
        self.assertEqual(len(np.unique(self.result())), 1)

    def test_resize(self):
        self.apply(width=40, height=20)
        self.assertEqual(self.result().shape[:2], (20, 40))

    def test_aspect_ratio(self):
        self.apply(width=40, height=20, aspect='true')
        self.assertEqual(self.result().shape[:2], (30, 40))

    def test_rotation(self):
        self.apply(rotation=90)
        self.assertEqual(self.result().shape[:2], (80, 60))

    def test_custom_rotation_expands(self):
        self.apply(rotation=45)
        self.assertGreater(self.result().shape[0], 60)

    def test_blur(self):
        original = self.result()
        self.apply(blur=3)
        self.assertFalse(np.array_equal(self.result(), original))

    def test_zero_blur_and_neutral_settings(self):
        original = self.result()
        self.apply()
        np.testing.assert_array_equal(self.result(), original)

    def test_edges(self):
        self.apply(edge='true')
        result = self.result()
        self.assertEqual(result.ndim, 2)
        self.assertEqual(set(np.unique(result)), {0, 255})

    def test_repeat_apply_uses_original(self):
        self.apply(brightness=50)
        first = self.result()
        self.apply(brightness=50)
        np.testing.assert_array_equal(first, self.result())

    def test_reset(self):
        original = self.result()
        self.apply(grayscale='true', width=20, height=20)
        self.assertEqual(self.client.post(f'/processing/{self.record_id}/reset/').status_code, 200)
        np.testing.assert_array_equal(original, self.result())
        self.assertEqual(ProcessingRecord.objects.get(pk=self.record_id).parameters, {})

    def test_bad_dimensions(self):
        self.assertEqual(self.apply(width=-1).status_code, 400)
        self.assertEqual(self.apply(width=20000, height=20000).status_code, 400)

    def test_invalid_numeric_parameters(self):
        for value in ['nan', 'inf', 'banana', 361]:
            self.assertEqual(self.apply(rotation=value).status_code, 400)
        self.assertEqual(self.apply(blur=-1).status_code, 400)

    def test_save_idempotent(self):
        self.apply(grayscale='true')
        first = self.client.post(f'/processing/{self.record_id}/save/').json()['id']
        second = self.client.post(f'/processing/{self.record_id}/save/').json()['id']
        self.assertEqual(first, second)
        self.assertEqual(ProcessingRecord.objects.filter(status='completed').count(), 1)

    def test_new_settings_create_new_saved_version(self):
        self.apply(grayscale='true')
        self.client.post(f'/processing/{self.record_id}/save/')
        self.apply(blur=2)
        self.client.post(f'/processing/{self.record_id}/save/')
        self.assertEqual(ProcessingRecord.objects.filter(status='completed').count(), 2)

    def test_draft_session_protected(self):
        other = Client()
        for suffix in ('apply', 'save', 'reset'):
            self.assertEqual(other.post(f'/processing/{self.record_id}/{suffix}/', DEFAULTS).status_code, 404)
        self.assertEqual(other.get(f'/images/{self.record_id}/original/').status_code, 404)
        self.assertEqual(other.get(f'/history/{self.record_id}/download/').status_code, 404)

    def test_drafts_excluded_from_history(self):
        self.assertEqual(self.client.get('/history/').context['page'].paginator.count, 0)
        self.assertEqual(self.client.get('/').context['images_processed'], 0)
