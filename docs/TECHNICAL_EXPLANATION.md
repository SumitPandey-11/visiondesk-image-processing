# Technical explanation

## Django and request flow

Django provides routing, templates, form validation, ORM, migrations, sessions, CSRF and test tools in one understandable framework. MVT separates the **model** (stored records), **view** (request handling) and **template** (HTML). A named route calls a view; the view validates data, calls a service, stores results, then returns HTML or JSON. JavaScript updates the existing Stitch controls after the server succeeds.

## Uploads and storage

Extension/browser MIME alone is insufficient. `decode_upload` checks size, verifies Pillow's decoded format, checks pixel count, verifies image integrity and reopens it for decoding. EXIF orientation is applied before inference. Transparent pixels are composited onto white. UUID filenames prevent collisions and user paths are not used for storage. Database metadata uses ImageFields pointing to local PNGs.

## YOLO inference

YOLOv8n is a pretrained single-stage detector; no training is performed. It predicts classes and bounding boxes, then the library filters confidence and applies non-maximum suppression to reduce overlapping duplicate detections. Confidence is a model score, not a guarantee of correctness. A higher threshold generally removes weaker predictions but can miss real objects.

The first request initializes the model from a configured local file. Later requests reuse it under a lock; CPU is the default. `xyxy` coordinates refer to the orientation-corrected original decoded image. Class names, scores and coordinates are converted to native Python values for JSONField. Pillow draws actual boxes/labels into the downloadable PNG. Counts are derived from those detections, and `perf_counter` measures work including initialization when applicable. Empty predictions are valid and keep the image unchanged.

## Image processing

NumPy represents pixels as arrays. Pillow works with RGB, whereas many OpenCV examples expect BGR; this application explicitly uses `COLOR_RGB2GRAY`, so it does not accidentally swap red and blue.

Operations always start from the original, in this order:

1. **Grayscale:** weighted RGB-to-gray conversion.
2. **Brightness:** multiply by percentage/100 and clip to 0–255.
3. **Contrast:** scale the distance from midpoint 127.5, then clip.
4. **Resize:** positive validated dimensions; aspect lock derives height from width. Area interpolation for shrinking, cubic otherwise.
5. **Rotation:** positive clockwise angle; Pillow expands the canvas and fills exposed pixels white. Output size is checked before allocating large transforms.
6. **Gaussian blur:** odd kernel `2 * intensity + 1`; intensity zero bypasses it.
7. **Canny:** grayscale input, configured low/high thresholds of 100/200. Produces actual binary edge pixels, not a CSS effect.

The neutral processing values preserve decoded pixels. Reset switches the draft back to its original file and clears settings/duration. Save creates a completed snapshot and links the draft to it. Repeated saves reuse that link until settings change. Shared image files are deleted only when no other record refers to them.

## ORM, SQLite and exports

`ProcessingRecord` stores operation, status, timestamps, batch UUID, dimensions, parameters and results. JSONFields fit variable-length object arrays and category dictionaries without extra tables. Drafts have session ownership and never appear in completed history. SQLite persists metadata across restarts; image files persist separately.

CSV uses the standard library writer and prefixes spreadsheet-formula-leading text with an apostrophe. JSON exports raw confidence scores and bounding boxes. FileResponse streams real PNGs with safe generated download names. Zero-object CSV has headers; JSON has empty detections and null average confidence.

## Reliability and tests

Form validation rejects invalid/non-finite numbers and oversized outputs. CSRF and POST protect mutations. Each detection image can fail independently. Technical errors are logged while API messages remain readable. Model failures do not stop dashboard or image processing. Draft image routes check sessions, and old drafts can be cleaned after 24 hours.

Django TestCase uses a separate database and temporary media directory. Model inference is mocked for deterministic tests, while real model smoke testing is separate. Tests cover all seven transformations, invalid inputs, session isolation, repeated save, exports, deletion and dashboard aggregation. Browser checks exercise actual upload/application/download interactions. See [TEST_REPORT.md](TEST_REPORT.md).

## Limitations to explain honestly

Synchronous CPU work can block a request, the model can misclassify or miss objects, and the first request is slower. This is loopback-only development software without user accounts. PNG normalization loses source metadata/transparency, and drafts do not automatically reappear after a page refresh. Public hosting requires additional security and operational work. Webcam/video/batch transformations are outside the implemented scope.
