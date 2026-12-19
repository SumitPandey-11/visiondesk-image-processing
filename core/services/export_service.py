import csv
from django.http import HttpResponse, JsonResponse


def safe_csv(value):
    text = str(value)
    return "'" + text if text.lstrip().startswith(('=', '+', '-', '@', '\t', '\r', '\n')) else text


def export_csv(record):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="detection-{record.pk}.csv"'
    writer = csv.writer(response)
    writer.writerow(['Image filename', 'Object ID', 'Object name', 'Confidence score', 'X1', 'Y1', 'X2', 'Y2', 'Processing date'])
    for item in record.detections:
        writer.writerow([safe_csv(record.original_filename), item['id'], safe_csv(item['name']), item['confidence'], *item['box'], record.created_at.isoformat()])
    return response


def export_json(record):
    response = JsonResponse({'image_filename': record.original_filename, 'model_name': record.model_name,
        'processing_date': record.created_at.isoformat(), 'confidence_threshold': record.confidence_threshold,
        'total_object_count': record.object_count, 'average_confidence': record.average_confidence,
        'processing_duration_seconds': record.duration, 'category_counts': record.category_counts,
        'detections': record.detections}, json_dumps_params={'indent': 2})
    response['Content-Disposition'] = f'attachment; filename="detection-{record.pk}.json"'
    return response
