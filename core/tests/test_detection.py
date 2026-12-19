from unittest.mock import patch
from core.models import ProcessingRecord
from core.services.detector import DetectionUnavailable
from .helpers import MediaTestCase, fake_detection, upload


class DetectionTests(MediaTestCase):
    @patch('core.services.detector.detect_image', side_effect=fake_detection)
    def test_multiple_images_shared_batch(self, model):
        response = self.client.post('/detection/run/', {'images': [upload(), upload('two.jpg', 'JPEG')], 'confidence': .5})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()['records']), 2)
        self.assertEqual(ProcessingRecord.objects.values('batch_id').distinct().count(), 1)
        self.assertEqual(model.call_count, 2)

    @patch('core.services.detector.detect_image', side_effect=fake_detection)
    def test_batch_partial_success(self, model):
        response = self.client.post('/detection/run/', {'images': [upload(), upload('bad.txt')], 'confidence': .5})
        self.assertEqual(len(response.json()['records']), 1)
        self.assertEqual(len(response.json()['errors']), 1)

    def test_confidence_validation(self):
        for value in (0, 1.1, 'nan', 'bad', ''):
            response = self.client.post('/detection/run/', {'images': upload(), 'confidence': value})
            self.assertEqual(response.status_code, 400)

    def test_file_count_validation(self):
        self.assertEqual(self.client.post('/detection/run/', {'confidence': .5}).status_code, 400)
        with self.settings(MAX_DETECTION_FILES=1):
            response = self.client.post('/detection/run/', {'images': [upload(), upload()], 'confidence': .5})
            self.assertEqual(response.status_code, 400)

    @patch('core.services.detector.detect_image', side_effect=lambda image, confidence: (image.copy(), [], {}, None, .01))
    def test_zero_objects_success(self, model):
        response = self.client.post('/detection/run/', {'images': upload(), 'confidence': .5})
        self.assertEqual(response.status_code, 200)
        record = ProcessingRecord.objects.get()
        self.assertEqual(record.object_count, 0)
        self.assertIsNone(record.average_confidence)
        csv = self.client.get(f'/history/{record.pk}/export/csv/').content.decode()
        self.assertEqual(len(csv.splitlines()), 1)

    @patch('core.services.detector.detect_image', side_effect=DetectionUnavailable('Model unavailable'))
    def test_model_failure_no_record(self, model):
        response = self.client.post('/detection/run/', {'images': upload(), 'confidence': .5})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(ProcessingRecord.objects.count(), 0)
        self.assertEqual(self.client.get('/processing/').status_code, 200)

    @patch('core.services.detector.detect_image', side_effect=fake_detection)
    def test_dashboard_accuracy(self, model):
        self.client.post('/detection/run/', {'images': [upload(), upload()], 'confidence': .5})
        context = self.client.get('/').context
        self.assertEqual(context['images_processed'], 2)
        self.assertEqual(context['objects_detected'], 2)
        self.assertEqual(context['detection_sessions'], 1)
        self.assertEqual(context['history_records'], 2)
