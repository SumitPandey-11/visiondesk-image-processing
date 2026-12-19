from collections import Counter
from threading import RLock
import logging
import time
from PIL import ImageDraw
from django.conf import settings

logger = logging.getLogger(__name__)
_model = None
_status = 'Model Not Loaded'
_lock = RLock()


class DetectionUnavailable(Exception):
    pass


def model_status():
    return _status


def load_model():
    """Initialize once, lazily; never download weights during a web request."""
    global _model, _status
    with _lock:
        if _model is not None:
            return _model
        _status = 'Loading Model'
        try:
            if not settings.MODEL_PATH.is_file():
                raise FileNotFoundError('Run manage.py download_model first.')
            from ultralytics import YOLO
            _model = YOLO(str(settings.MODEL_PATH), task='detect')
            _status = 'Model Ready'
            return _model
        except Exception as exc:
            _model = None
            _status = 'Model Unavailable'
            logger.exception('Model initialization failed')
            raise DetectionUnavailable('Detection model unavailable. Run the download_model command and try again.') from exc


def detect_image(image, confidence):
    """Return actual YOLO boxes in original decoded-image pixel coordinates."""
    started = time.perf_counter()
    with _lock:
        model = load_model()
        try:
            prediction = model.predict(image, conf=confidence, device=settings.INFERENCE_DEVICE, verbose=False)[0]
            detections = []
            for index, box in enumerate(prediction.boxes):
                detections.append({'id': index + 1, 'name': model.names[int(box.cls.item())],
                                   'confidence': float(box.conf.item()),
                                   'box': [float(v) for v in box.xyxy[0].tolist()]})
        except Exception as exc:
            logger.exception('Inference failed')
            raise DetectionUnavailable('Object detection failed. Please try another image.') from exc
    result = image.copy()
    draw = ImageDraw.Draw(result)
    for item in detections:
        draw.rectangle(item['box'], outline='#2F5D8A', width=max(2, image.width // 300))
        x, y = item['box'][:2]
        label = f"{item['name']} {item['confidence']:.0%}"
        bounds = draw.textbbox((x, max(0, y - 14)), label)
        draw.rectangle(bounds, fill='#0F213A')
        draw.text((x, max(0, y - 14)), label, fill='white')
    counts = dict(Counter(d['name'] for d in detections))
    average = sum(d['confidence'] for d in detections) / len(detections) if detections else None
    return result, detections, counts, average, time.perf_counter() - started
