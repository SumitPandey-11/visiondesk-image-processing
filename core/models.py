import uuid
from django.db import models


class ProcessingRecord(models.Model):
    class Operation(models.TextChoices):
        DETECTION = 'detection', 'Object Detection'
        PROCESSING = 'processing', 'Image Processing'

    original_filename = models.CharField(max_length=255)
    operation = models.CharField(max_length=12, choices=Operation.choices)
    original_image = models.ImageField(upload_to='originals/')
    result_image = models.ImageField(upload_to='processed/')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    object_count = models.PositiveIntegerField(default=0)
    detections = models.JSONField(default=list)
    category_counts = models.JSONField(default=dict)
    confidence_threshold = models.FloatField(null=True, blank=True)
    average_confidence = models.FloatField(null=True, blank=True)
    duration = models.FloatField(default=0)
    parameters = models.JSONField(default=dict)
    original_width = models.PositiveIntegerField(default=0)
    original_height = models.PositiveIntegerField(default=0)
    result_width = models.PositiveIntegerField(default=0)
    result_height = models.PositiveIntegerField(default=0)
    original_format = models.CharField(max_length=10, default='PNG')
    model_name = models.CharField(max_length=40, blank=True)
    batch_id = models.UUIDField(default=uuid.uuid4, db_index=True)
    status = models.CharField(max_length=10, default='draft', choices=[('draft', 'Draft'), ('completed', 'Completed')], db_index=True)
    session_key = models.CharField(max_length=40, blank=True)
    saved_record = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        ordering = ['-created_at', '-pk']

    def __str__(self):
        return self.original_filename

    @property
    def confidence_percent(self):
        return None if self.average_confidence is None else round(self.average_confidence * 100, 1)
