# VisionDesk

Image processing and object detection application for the **WebSeeder Technologies Python Developer Intern technical assessment**. Author: **Sumit Pandey**.

VisionDesk runs locally with Django, SQLite, OpenCV and pretrained YOLOv8n. It preserves the supplied Stitch layouts and replaces their sample data with real uploads, inference and persistent history.

## Features

- Single/multiple image detection (up to 10 files), drag-and-drop, previews, removal, confidence threshold, actual boxes, category counts and per-image exports.
- Grayscale, brightness, contrast, resize, aspect-ratio preservation, expanded-canvas rotation, Gaussian blur and Canny edges.
- Session-owned drafts; Apply always reads the original. Reset restores defaults. Repeated Save of an unchanged result does not duplicate history.
- Persistent history, filename search, operation filters, 20-record pagination, details, confirmed POST deletion and safe shared-file cleanup.
- PNG downloads, formula-safe CSV and JSON detection exports, including successful zero-object runs.
- Dynamic dashboard, truthful lazy-model status, responsive text navigation, locally compiled CSS and system font fallbacks.
- Content validation, EXIF correction, upload/pixel limits, CSRF protection and logged server errors.

## Stack and structure

Python 3.12.4; Django 5.2.20; SQLite; Pillow 13.0.0; NumPy 2.5.5; OpenCV 5.1.0.95; Ultralytics 8.4.247; PyTorch 2.16.0; torchvision 0.29.2. Exact tested dependencies are pinned in [requirements.txt](requirements.txt). Only `opencv-python` is installed, not competing OpenCV variants.

```text
visiondesk/          Django settings and root routing
core/
  models.py         ProcessingRecord and draft/completed states
  forms.py          Numeric parameter validation
  validators.py     Image-content validation and normalization
  views.py          Requests, drafts, dashboard and history
  services/         Detector, processor, storage and exports
  management/       download_model, smoke_detection, cleanup_drafts
  migrations/       Database schema
  tests/            Automated Django/unittest tests
templates/          Five Stitch-derived pages and shared includes
static/             Local CSS and vanilla JavaScript
stitch_reference/   Unmodified original HTML references
docs/               Demo, technical explanation, test report and dependency inventory
media/              Local generated PNGs (ignored by Git)
model_weights/      Downloaded model (ignored by Git)
```

### Architecture

Browser → named Django URL → view/form validation → focused service → ORM/file storage → JSON or Django template. Vanilla JavaScript uses Fetch/FormData with CSRF tokens. Images are stored on disk; metadata and detection objects are stored in SQLite JSONFields. No external inference API, authentication pages, training, background queues or frontend framework is required.

## Installation (Windows PowerShell)

Prerequisites: Python 3.12 x64, disk space for PyTorch and uploads, internet for the initial dependency/model download. GPU is not required. Node.js is only needed when rebuilding CSS, not for normal use.

From the project directory, reuse `.venv` if it already exists:

```powershell
# First installation only:
py -3.12 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Initialize database and download official model:
& .\.venv\Scripts\python.exe manage.py migrate
& .\.venv\Scripts\python.exe manage.py download_model

# Start on loopback only:
& .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Open **http://127.0.0.1:8000/**. Stop the terminal server with Ctrl+C. A VS Code task named “VisionDesk development server” is also provided locally. If port 8000 is occupied by the already-running instance, use that instance or stop it before restarting.

The model command downloads `yolov8n.pt` from the [official Ultralytics assets release](https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt), writes it atomically, then checks initialization. Requests never silently download weights. The web process independently loads the model on its first detection request and reuses it behind a lock. Model Ready is shown only after initialization in that process. First inference is slower than warm inference.

### Configuration

[.env.example](.env.example) lists environment variables; the app does **not** automatically load `.env`. Set values in PowerShell, for example `$env:INFERENCE_DEVICE = 'cpu'`.

- `DJANGO_SECRET_KEY`: environment secret; otherwise a random persistent `.local-secret` is generated and excluded from Git.
- `DJANGO_DEBUG`: defaults to `1` for localhost.
- `MODEL_PATH`, `INFERENCE_DEVICE`: default to `model_weights/yolov8n.pt` and `cpu`.
- `MAX_UPLOAD_BYTES`, `MAX_IMAGE_PIXELS`, `MAX_DETECTION_FILES`: defaults 10 MiB, 20 million pixels and 10 files. Browser defaults match these limits; update browser validation if changing limits.
- Display timezone: Asia/Kolkata. Stored timestamps are timezone-aware.

## Usage and behavior

**Detection:** select valid JPG/JPEG/PNG files, set confidence, Run Detection, then select an image tab. Each successful image is saved immediately; failures in a batch do not discard successes. Confidence is stored in 0–1 and displayed as a percentage. Boxes use decoded, orientation-corrected original-image pixel coordinates. Zero objects is a successful result with an unannotated image and header-only CSV.

**Processing:** Browse Image, choose settings, Apply Changes, then Save to History or Download. Unsaved control changes must be applied before save/download. Rotation uses positive clockwise angles and expands the canvas. Order: grayscale → brightness → contrast → resize → rotation → blur → edges. Brightness and contrast are neutral at 100; rotation and blur at 0. Aspect preservation treats width as authoritative on the server. Canny defaults are 100/200 in settings.

JPEG and PNG are verified and decoded with Pillow. EXIF orientation is applied. Alpha is composited onto white. Images are stored as normalized PNGs without original metadata; “original” means unchanged decoded pixels after normalization, not the original encoded file bytes. RGB arrays are used consistently; OpenCV grayscale conversion explicitly uses RGB rather than BGR. Blur intensity `n` gives an odd kernel `2n+1`; zero bypasses blur.

**History:** search/filter, inspect details, export or delete with confirmation. Shared image files are retained while another draft/history record references them. Drafts are excluded from history and dashboard; drafts older than 24 hours are cleaned on the next processing upload or with:

```powershell
& .\.venv\Scripts\python.exe manage.py cleanup_drafts
```

### Dashboard definitions

Images Processed and History Records both count currently stored completed image records. Objects Detected sums their object counts. Detection Sessions counts distinct batch IDs among completed detection records. Deleting records updates these totals; deleting the last image of a batch removes that batch from the session count. Recent Activity shows the latest five completed records. Fresh databases display zero.

## Verification

```powershell
& .\.venv\Scripts\python.exe manage.py check
& .\.venv\Scripts\python.exe manage.py test
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe manage.py smoke_detection 'C:\path with spaces\image.jpg'
```

The smoke command performs real inference and writes `.tmp/smoke-result.png` without adding history. Automated tests use temporary storage/database and mock inference, so they do not download weights. See [actual test results](docs/TEST_REPORT.md), [demo guide](docs/DEMO_GUIDE.md) and [interview explanation](docs/TECHNICAL_EXPLANATION.md).

### Local CSS

Compiled CSS is included. To change styling, preserve the reference tokens and rebuild:

```powershell
npm ci
npm run build:css
```

Tailwind 3.4.17 and its forms plugin are build-time dependencies only. Original colours, 220px sidebar, spacing, cards and responsive grids are retained. Shared sidebar/header/templates replace duplicated markup. Fixed 1024px minimum heights became viewport heights. Sample images/results, fake timeouts, state-preview buttons and design-only attributes were removed from application templates. Custom rotation uses a numeric field so arbitrary angles can be entered. Inter is used when installed, otherwise Arial/system sans-serif; no remote font requests are required.

## Errors, limitations and submission

Invalid inputs return readable errors; technical failures are logged to the server terminal. Missing records/files return 404, unsupported methods 405, model unavailability 503, and unexpected API failures 500. Database and failed-storage operations are handled without knowingly creating completed records for failed images.

This is a **local single-user development application**, not a public service. Public deployment needs authentication/authorization, DEBUG disabled, HTTPS, production serving, request throttling, storage quotas and retention scheduling. SQLite and synchronous CPU inference are unsuitable for heavy concurrent workloads. Detection is limited to the pretrained model's classes and may miss/misclassify objects. Alpha/EXIF metadata is not preserved. Unsaved drafts are not restored automatically in the browser after refresh.

Optional webcam/video detection, batch transformations and public API were intentionally not implemented. No unfinished controls are exposed. The demo video must be recorded manually. No GitHub remote/push is performed; suggested repository name: `visiondesk-image-processing`.

Source, migrations, local assets and docs belong in Git. Virtual environments, database, images, weights, secrets, logs, test artifacts and node_modules are ignored. Review [third-party licensing](THIRD_PARTY_NOTICES.md), especially Ultralytics AGPL obligations, before distributing or deploying the project.
