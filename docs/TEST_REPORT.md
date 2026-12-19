# Verification report

Verified locally on **2026-12-19**, Windows, Python **3.12.4**, CPU inference. These are executed results, not predicted results.

## Automated checks

| Check | Actual result |
| --- | --- |
| `python manage.py check` | No issues, 0 silenced |
| `python manage.py test --verbosity 1` | **54 tests passed in 2.432 seconds**, 0 failures/errors |
| `python manage.py makemigrations --check --dry-run` | No changes detected |
| Initial and core migrations | Applied successfully |
| `python -m pip check` | No broken requirements |
| `npm run build:css` | Local CSS compiled successfully |

The 54 tests cover page responses, JPEG/PNG uploads, missing/empty/corrupt/unsupported files, format spoofing, size/pixel limits, EXIF orientation, alpha compositing, all seven operations, neutral settings, non-cumulative processing, aspect ratio, invalid numbers, reset, idempotent saving, session isolation, batch/partial-success inference, threshold limits, zero detections, model failure, dashboard metrics, history search/filter/detail/delete, CSRF, shared-file retention, PNG/CSV/JSON exports and missing files. Automated model calls are mocked; real inference is tested separately below.

## Real YOLOv8n inference

Official `yolov8n.pt` downloaded and initialized through `download_model`. Test photo: Ultralytics' bus example (810 × 1080), kept in ignored `.tmp/`. Confidence threshold 0.50, CPU.

- Browser HTTP POST returned **200**, **4 objects: 1 bus, 3 people**.
- Average confidence: **0.8543000966 (85.4%)**.
- Warm browser inference duration: **0.3634566 seconds**.
- Independent `smoke_detection` command: same objects and confidence; **14.369742 seconds** including fresh-process loading. Pixel comparison confirmed annotations changed the output.
- Generated white 320 × 240 PNG: **0 objects**, empty categories, null average confidence and unchanged output pixels. Independent cold-process duration: **8.2245814 seconds**.
- Real browser batch of bus + blank image: both succeeded; switching to blank showed zero count and the no-objects message. Blank image warm duration was approximately **303 ms**.

Timing varies by hardware, cold start and load; no performance guarantee is implied.

## Integrated browser and HTTP checks

- Actual file upload and pre-detection previews worked.
- Grayscale + width 400/aspect lock + 30-degree rotation produced a **614 × 663** output in approximately **96 ms**.
- Save succeeded; saving again returned the same record ID and “already saved.”
- Reset restored **810 × 1080**, cleared parameters and restored default controls.
- History filename search returned the real matching record. Delete Cancel preserved it; confirmed deletion removed it and displayed success. Its detail URL subsequently returned **404**.
- Dashboard, detection, processing, history and a real details page each returned **200**.
- Image, CSV and JSON exports returned **200** with correct media types. PNG had the valid PNG signature; the four-object CSV contained **5 rows including its header**; JSON matched **1 bus and 3 people**.
- The development server was stopped and restarted. A prior saved record remained readable with unchanged filename, categories and object count; all five page types and exports still returned **200**.
- Desktop layout check at 1280px confirmed a **220px sidebar**, static desktop placement and the reference 12-column processing grid. Mobile-width checks confirmed the Menu control and no document-width overflow on processing; Menu/Close interactions were exercised.
- Production templates use local CSS and contain no remote sample image URLs, fake inference timeouts or CSS-filter processing.

## Fixes made during verification

- Model-unavailable batches now return HTTP **503** when no image succeeds, rather than a validation-only 400.
- Removed unrestricted development media serving; images use record/session-aware routes.
- Removed one-time scaffolding/conversion scripts after their work was complete.

## Scope and remaining manual work

The editor Problems integration was unavailable; Django checks, executed tests and browser/HTTP checks supplied verification instead. Integrated-browser resizing interfered with desktop screenshots, so this is not a pixel-perfect screenshot certification. A final full-window visual review in the user's default browser is recommended before recording the demo.

The manual demo video and any approved GitHub publication remain user tasks. No webcam/video detection, batch transformations or public API is included. Existing user records were preserved; verification created real additional history records, so this working database is not an empty-install demo. Tests use an isolated temporary database/media directory.
