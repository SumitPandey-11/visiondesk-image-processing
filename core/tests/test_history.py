from pathlib import Path
from unittest.mock import patch
from django.test import Client
from core.models import ProcessingRecord
from .helpers import MediaTestCase, fake_detection, upload


class HistoryTests(MediaTestCase):
    def setUp(self):
        super().setUp()
        with patch('core.services.detector.detect_image', side_effect=fake_detection):
            self.client.post('/detection/run/', {'images': upload('street.png'), 'confidence': .5})
        self.record = ProcessingRecord.objects.get()

    def test_detail(self):
        self.assertContains(self.client.get(f'/history/{self.record.pk}/'), 'street.png')

    def test_missing_detail(self):
        self.assertEqual(self.client.get('/history/99999/').status_code, 404)

    def test_search_filter(self):
        self.assertEqual(self.client.get('/history/?q=street&operation=detection').context['page'].paginator.count, 1)
        self.assertEqual(self.client.get('/history/?q=absent').context['page'].paginator.count, 0)
        self.assertEqual(self.client.get('/history/?operation=processing').context['page'].paginator.count, 0)

    def test_delete_removes_database_and_files(self):
        paths = [Path(self.record.original_image.path), Path(self.record.result_image.path)]
        self.assertEqual(self.client.post(f'/history/{self.record.pk}/delete/').status_code, 302)
        self.assertFalse(ProcessingRecord.objects.exists())
        self.assertTrue(all(not path.exists() for path in paths))
        self.assertEqual(self.client.get('/').context['objects_detected'], 0)

    def test_delete_get_rejected(self):
        self.assertEqual(self.client.get(f'/history/{self.record.pk}/delete/').status_code, 405)

    def test_csrf_enforced(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(f'/history/{self.record.pk}/delete/').status_code, 403)
        self.assertTrue(ProcessingRecord.objects.exists())

    def test_csv_matches_record(self):
        response = self.client.get(f'/history/{self.record.pk}/export/csv/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('street.png,1,person,0.9,10,10,30,40', response.content.decode())

    def test_csv_formula_injection(self):
        self.record.original_filename = '=SUM(1).png'
        self.record.save()
        response = self.client.get(f'/history/{self.record.pk}/export/csv/')
        self.assertIn("'=SUM(1).png", response.content.decode())

    def test_json_matches_record(self):
        data = self.client.get(f'/history/{self.record.pk}/export/json/').json()
        self.assertEqual(data['detections'][0]['box'], [10, 10, 30, 40])
        self.assertEqual(data['total_object_count'], 1)

    def test_image_download(self):
        response = self.client.get(f'/history/{self.record.pk}/download/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(b''.join(response.streaming_content).startswith(b'\x89PNG'))

    def test_missing_file(self):
        Path(self.record.result_image.path).unlink()
        self.assertEqual(self.client.get(f'/history/{self.record.pk}/download/').status_code, 404)

    def test_shared_files_not_removed(self):
        old = self.record.pk
        self.record.pk = None
        self.record.save()
        self.client.post(f'/history/{old}/delete/')
        self.assertTrue(Path(self.record.original_image.path).exists())
        self.assertTrue(Path(self.record.result_image.path).exists())

    def test_processing_detail_and_no_detection_exports(self):
        self.record.operation = 'processing'
        self.record.parameters = {'grayscale': True}
        self.record.save()
        response = self.client.get(f'/history/{self.record.pk}/')
        self.assertContains(response, 'Applied Transformations')
        self.assertNotContains(response, 'Export CSV')
        self.assertEqual(self.client.get(f'/history/{self.record.pk}/export/json/').status_code, 404)
