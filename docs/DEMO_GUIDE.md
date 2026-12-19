# VisionDesk demo (8–10 minutes)

Record the working localhost application manually. Use images you have permission to show. Prepare a street/object photograph, a second image, an empty white PNG and an invalid text file. Do not present test fixture detections as manually annotated ground truth.

| Time | Demonstration |
| --- | --- |
| 0:00–0:40 | Introduce Sumit Pandey, the WebSeeder Python intern assessment and the local Django/OpenCV/YOLO stack. Show dynamic dashboard metrics and explain that existing demo records affect totals. |
| 0:40–2:00 | Object Detection: upload one image; show filename, preview and removal. Run actual CPU inference. Explain class labels, percentage confidence, bounding boxes, category counts and measured duration. First model load can take several seconds. |
| 2:00–3:00 | Add two images, run a batch, switch tabs and verify that statistics/images/exports follow the selected image. Change confidence and rerun. Upload the white image to show valid zero-object output. |
| 3:00–5:15 | Image Processing: grayscale on/off, brightness, contrast, resize with aspect lock, left/right and custom rotation, Gaussian blur, Canny edges. Apply settings and compare original/result. Reset and show defaults restored. Apply again, save twice (no duplicate), download the real PNG. |
| 5:15–6:30 | History: filename search, operation filters, details, original/result dimensions and transformation settings. Open a detection record, download PNG and inspect actual CSV/JSON contents. |
| 6:30–7:15 | Cancel a deletion, then confirm deletion of a disposable record. Return to dashboard to show changed totals. Try an unsupported file or corrupt image and show the readable error. |
| 7:15–8:00 | Restart the local server; reopen a saved history record to demonstrate SQLite/file persistence. Explain that model status resets until the web process loads it again. |
| 8:00–9:30 | Show models, validators, detector, image processor and tests. Run `manage.py check` and `manage.py test`. Discuss one real challenge: replacing Stitch's simulated data/CSS filters, preserving orientation/alpha, avoiding repeated saves, or handling cold-start model loading. |

Before recording: verify the server, weights, CSS and test commands. Open exported files locally to confirm the rows match the chosen record. Do not show `.local-secret` or unrelated personal files. Optional video/webcam/API features are not implemented. See [test report](TEST_REPORT.md) for measured results rather than inventing performance numbers.
