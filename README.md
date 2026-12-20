# VisionDesk

Django computer vision application for the WebSeeder Technologies Python Developer Intern assessment.

## Stack and features
Python 3.12, Django, SQLite, Ultralytics YOLOv8n, CPU PyTorch, OpenCV, NumPy, Pillow, Tailwind CSS and vanilla JavaScript.

Single/batch image uploads, validation and previews; object detection with confidence thresholds, annotated boxes and category counts; grayscale, brightness, contrast, resize, rotation, blur and edges; reset/save; persistent history, search and deletion; PNG, CSV and JSON downloads.

## Local setup
Reuse an existing virtual environment. For a fresh checkout:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py download_model
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/. Set environment variables in the shell; `.env` is not automatically loaded. Compiled CSS is included. To change styles, run `npm ci` followed by `npm run build:css`.

## Verification
Latest local run: 54 tests passed in 2.893 seconds; Django check passed; no pending migrations; 133 static files collected. Real CPU inference was previously verified with 12 objects (9 people, 2 bicycles, 1 skateboard), 75.86% average confidence and modified annotation pixels. Timing varies by machine and warm/cold model state.

```powershell
python manage.py check
python manage.py test
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py smoke_detection "path\to\image.jpeg"
```

## Deployment proposal: Railway
Not deployed; no verified public URL. Paid hosting requires owner approval. Hobby is $5/month minimum, not a flat unlimited fee. Usage is billed for memory, CPU, storage and traffic. Free 512 MB memory is not considered sufficient without measurement. Render free lacks persistent disks; Hugging Face ephemeral storage does not directly satisfy persistent SQLite requirements.

After approval:
1. Sign in to Railway and create a project from this GitHub repository, branch `main`.
2. Use the included Dockerfile. Attach a persistent volume at `/data`; use one replica.
3. Configure `DJANGO_SETTINGS_MODULE=visiondesk.production`, `VISIONDESK_DATA_DIR=/data`, a private random `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` containing the generated hostname, and `DJANGO_CSRF_TRUSTED_ORIGINS=https://<hostname>`.
4. Generate an HTTPS domain targeting the assigned `PORT`. Set usage alerts and an agreed spending cap before deployment.
5. Startup runs migrations, static collection and official model initialization, then Gunicorn with one worker/two threads. Existing weights are reused. SQLite, images and weights live under `/data`.
6. Verify uploads, real inference, processing, exports and persistence after restart. Back up the volume regularly.

The Docker build is not locally verified (Docker unavailable). Exact Linux CPU wheels and production dependencies must pass the hosting build before deployment can be certified. Existing OpenCV is retained with Linux runtime libraries to avoid conflicting OpenCV distributions.

## Structure
- `core/`: views, validation, models, services, management commands and tests.
- `visiondesk/`: local and production settings, URL routing and WSGI.
- `templates/`, `static/`: interface and frontend assets.
- `docs/`: test evidence, dependency licences, technical explanation and demo guide.

## Limitations and credits
This is a shared assessment demo, not a multi-user private service: completed records are visible to visitors and can be deleted. Do not upload private images to a public deployment. No authentication, quotas or background job queue; CPU inference is synchronous. Hosting memory, load and Linux compatibility remain to be measured. SQLite requires a persistent volume and one instance.

The interface derives from supplied Stitch references; implementation and verification used AI assistance. See [third-party notices](THIRD_PARTY_NOTICES.md), [dependency licences](docs/DEPENDENCY_LICENSES.md), [test report](docs/TEST_REPORT.md) and [demo guide](docs/DEMO_GUIDE.md). Ultralytics licensing obligations apply. Gunicorn uses the MIT licence; WhiteNoise uses the MIT licence.
