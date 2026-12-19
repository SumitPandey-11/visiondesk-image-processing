from functools import wraps
import logging
import uuid
from datetime import timedelta
from PIL import Image
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Sum
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from .forms import DetectionForm, ProcessingForm
from .models import ProcessingRecord
from .services import detector, export_service, storage_service
from .validators import decode_upload

logger = logging.getLogger(__name__)


def api_errors(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        try:
            return view(request, *args, **kwargs)
        except Http404:
            return JsonResponse({'error': 'Record not found.'}, status=404)
        except ValidationError as exc:
            return JsonResponse({'error': ' '.join(exc.messages)}, status=400)
        except detector.DetectionUnavailable as exc:
            return JsonResponse({'error': str(exc)}, status=503)
        except Exception:
            logger.exception('Application operation failed')
            return JsonResponse({'error': 'The operation could not be completed. Please try again.'}, status=500)
    return wrapped


def completed():
    return ProcessingRecord.objects.filter(status='completed')


def record_data(record):
    return {'id': record.pk, 'filename': record.original_filename,
            'original': reverse('record_image', args=[record.pk, 'original']),
            'result': reverse('record_image', args=[record.pk, 'result']),
            'width': record.original_width, 'height': record.original_height,
            'result_width': record.result_width, 'result_height': record.result_height,
            'format': record.original_format, 'duration': record.duration,
            'count': record.object_count, 'categories': record.category_counts,
            'average': record.average_confidence, 'detections': record.detections,
            'parameters': record.parameters,
            'download': reverse('download', args=[record.pk]),
            'csv': reverse('export_csv', args=[record.pk]),
            'json': reverse('export_json', args=[record.pk])}


@require_GET
def dashboard(request):
    records = completed()
    context = {'images_processed': records.count(), 'history_records': records.count(),
               'objects_detected': records.aggregate(total=Sum('object_count'))['total'] or 0,
               'detection_sessions': records.filter(operation='detection').values('batch_id').distinct().count(),
               'recent': records[:5]}
    return render(request, 'dashboard.html', context)


@require_GET
def detection(request):
    return render(request, 'object_detection.html')


@require_GET
def processing(request):
    return render(request, 'image_processing.html')


@require_GET
def model_status(request):
    return JsonResponse({'status': detector.model_status()})


@require_POST
@api_errors
def run_detection(request):
    form = DetectionForm(request.POST)
    if not form.is_valid():
        raise ValidationError('Confidence threshold must be between 0.10 and 1.00.')
    files = request.FILES.getlist('images')
    if not 1 <= len(files) <= settings.MAX_DETECTION_FILES:
        raise ValidationError(f'Select between 1 and {settings.MAX_DETECTION_FILES} images.')
    batch = uuid.uuid4()
    records, errors = [], []
    failure_status = 400
    for upload in files:
        try:
            image, image_format = decode_upload(upload)
            result, details, counts, average, duration = detector.detect_image(image, form.cleaned_data['confidence'])
            record = storage_service.create_record(image, result, upload.name, image_format,
                operation='detection', status='completed', batch_id=batch,
                detections=details, object_count=len(details), category_counts=counts,
                average_confidence=average, duration=duration, model_name='YOLOv8n',
                confidence_threshold=form.cleaned_data['confidence'])
            records.append(record_data(record))
        except ValidationError as exc:
            errors.append(f'{upload.name}: {" ".join(exc.messages)}')
        except detector.DetectionUnavailable as exc:
            failure_status = 503
            errors.append(f'{upload.name}: {exc}')
        except Exception:
            failure_status = 500
            logger.exception('Could not process batch image')
            errors.append(f'{upload.name}: Processing failed. Please try again.')
    return JsonResponse({'records': records, 'errors': errors, 'model_status': detector.model_status()}, status=200 if records else failure_status)


def owned_draft(request, pk):
    if not request.session.session_key:
        raise Http404
    return get_object_or_404(ProcessingRecord, pk=pk, status='draft', session_key=request.session.session_key)


def cleanup_drafts():
    for record in ProcessingRecord.objects.filter(status='draft', updated_at__lt=timezone.now() - timedelta(days=1)):
        names = [record.original_image.name, record.result_image.name]
        record.delete()
        storage_service.remove_unreferenced(names)


@require_POST
@api_errors
def upload_processing(request):
    cleanup_drafts()
    image, image_format = decode_upload(request.FILES.get('image'))
    if not request.session.session_key:
        request.session.create()
    record = storage_service.create_record(image, image, request.FILES['image'].name, image_format,
        operation='processing', session_key=request.session.session_key)
    return JsonResponse(record_data(record), status=201)


@require_POST
@api_errors
def apply_processing(request, pk):
    record = owned_draft(request, pk)
    form = ProcessingForm(request.POST)
    if not form.is_valid():
        raise ValidationError([f'{key}: {", ".join(errors)}' for key, errors in form.errors.items()])
    from .services.image_processor import process_image
    with record.original_image.open('rb') as handle, Image.open(handle) as image:
        result, duration = process_image(image, form.cleaned_data)
    old_name = record.result_image.name
    new_name = storage_service.save_image(result, 'processed')
    try:
        record.result_image = new_name
        record.result_width, record.result_height = result.size
        record.duration = duration
        if record.parameters != form.cleaned_data:
            record.saved_record = None
        record.parameters = form.cleaned_data
        record.save()
    except Exception:
        storage_service.remove_unreferenced([new_name])
        raise
    storage_service.remove_unreferenced([old_name])
    return JsonResponse(record_data(record))


@require_POST
@api_errors
def reset_processing(request, pk):
    record = owned_draft(request, pk)
    old_name = record.result_image.name
    record.result_image = record.original_image.name
    record.result_width, record.result_height = record.original_width, record.original_height
    record.parameters = {}
    record.duration = 0
    record.saved_record = None
    record.save()
    storage_service.remove_unreferenced([old_name])
    return JsonResponse(record_data(record))


@require_POST
@api_errors
def save_processing(request, pk):
    with transaction.atomic():
        record = owned_draft(request, pk)
        if record.saved_record_id and completed().filter(pk=record.saved_record_id).exists():
            return JsonResponse({'id': record.saved_record_id, 'message': 'This result is already saved.'})
        fields = {field.name: getattr(record, field.name) for field in ProcessingRecord._meta.fields
                  if field.name not in {'id', 'created_at', 'updated_at', 'saved_record'}}
        fields.update(status='completed', session_key='')
        saved = ProcessingRecord.objects.create(**fields)
        record.saved_record = saved
        record.save(update_fields=['saved_record', 'updated_at'])
    return JsonResponse({'id': saved.pk, 'message': 'Result saved to Processing History.'}, status=201)


@require_GET
def history(request):
    records = completed()
    query = request.GET.get('q', '').strip()
    operation = request.GET.get('operation', '')
    if query:
        records = records.filter(original_filename__icontains=query)
    if operation in {'detection', 'processing'}:
        records = records.filter(operation=operation)
    page = Paginator(records, 20).get_page(request.GET.get('page'))
    return render(request, 'processing_history.html', {'page': page, 'query': query, 'operation': operation})


@require_GET
def history_detail(request, pk):
    record = get_object_or_404(completed(), pk=pk)
    return render(request, 'history_details.html', {'record': record})


@require_POST
def delete_record(request, pk):
    record = get_object_or_404(completed(), pk=pk)
    names = [record.original_image.name, record.result_image.name]
    try:
        record.delete()
        storage_service.remove_unreferenced(names)
        messages.success(request, 'Processing record deleted successfully.')
    except Exception:
        logger.exception('Deletion failed')
        messages.error(request, 'Could not delete the record. Please try again.')
    return redirect('history')


def accessible_record(request, pk):
    record = get_object_or_404(ProcessingRecord, pk=pk)
    if record.status != 'completed' and (not request.session.session_key or record.session_key != request.session.session_key):
        raise Http404
    return record


def image_response(record, original=False, download=False):
    field = record.original_image if original else record.result_image
    try:
        return FileResponse(field.open('rb'), content_type='image/png', as_attachment=download,
                            filename=f'visiondesk-{record.pk}.png')
    except (OSError, ValueError) as exc:
        raise Http404('Image file is unavailable.') from exc


@require_GET
def record_image(request, pk, kind):
    if kind not in {'original', 'result'}:
        raise Http404
    return image_response(accessible_record(request, pk), original=kind == 'original')


@require_GET
def download(request, pk):
    return image_response(accessible_record(request, pk), download=True)


@require_GET
def export_record(request, pk, kind):
    record = get_object_or_404(completed(), pk=pk, operation='detection')
    return export_service.export_csv(record) if kind == 'csv' else export_service.export_json(record)
