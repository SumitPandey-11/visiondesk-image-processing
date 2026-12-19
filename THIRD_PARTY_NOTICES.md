# Third-party notices

No third-party library source or pretrained weights were modified. Installed versions are pinned in [requirements.txt](requirements.txt); build packages are pinned in [package-lock.json](package-lock.json). Full wheel/binary distribution notices remain in their installed packages. This document is an attribution inventory, not a replacement for their license terms.

| Component | Source | License | Purpose / modifications |
| --- | --- | --- | --- |
| Python | https://www.python.org/ | PSF license | Runtime and standard-library csv/json; unmodified |
| Django / asgiref | https://www.djangoproject.com/ | BSD-3-Clause | Web framework, ORM and request support; unmodified |
| SQLite | https://sqlite.org/copyright.html | Public domain | Persistent local database; unmodified |
| Pillow | https://python-pillow.org/ | MIT-CMU (with bundled-library notices) | Decode, EXIF, compositing, rotation, drawing, PNG output; unmodified |
| NumPy | https://numpy.org/ | BSD-3-Clause; wheel also declares 0BSD, MIT, Zlib, CC0-1.0 | Pixel arrays; unmodified |
| OpenCV / opencv-python | https://github.com/opencv/opencv-python | Apache-2.0; bundled dependencies carry their own notices | Resize, grayscale, blur, Canny; unmodified |
| PyTorch | https://pytorch.org/ | BSD-3-Clause core; installed wheel includes Apache-2.0, LLVM exception, BSD-2-Clause, BSL-1.0, ISC, MIT, Zlib components | CPU neural-network inference; unmodified |
| torchvision | https://github.com/pytorch/vision | BSD-3-Clause | Detection support; unmodified |
| Ultralytics, THOP | https://github.com/ultralytics/ultralytics | AGPL-3.0 (or separately obtained Enterprise terms) | YOLO inference/model utilities; unmodified |
| Ultralytics platform SDK | https://github.com/ultralytics/sdk | AGPL-3.0-only in installed metadata | Transitive dependency; no remote inference integration |
| YOLOv8n pretrained weights | https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt | Ultralytics AGPL-3.0 / Enterprise licensing terms | Unmodified pretrained detection weights; downloaded locally, not committed |
| Tailwind CSS 3.4.17 | https://github.com/tailwindlabs/tailwindcss | MIT | Local compiled utilities; project token configuration only |
| @tailwindcss/forms 0.5.10 | https://github.com/tailwindlabs/tailwindcss-forms | MIT | Form-control styling; unmodified |
| Stitch references | Supplied by the candidate | Rights retained by original owners; no independent license asserted | Original HTML preserved; production templates adapted to Django and real data |

## Ultralytics obligations

The [official licensing page](https://www.ultralytics.com/license) and [repository license](https://github.com/ultralytics/ultralytics/blob/main/LICENSE) describe AGPL-3.0 and Enterprise options. AGPL is not MIT: redistribution and applicable network use involve source-availability obligations, notices and the corresponding license terms. Ultralytics states that its AGPL option expects the project to be open-sourced under AGPL, while proprietary use requires its Enterprise terms. Do not represent this entire application as permissively licensed or distribute a closed-source combined application without resolving those obligations. No Enterprise license has been obtained by this project. Review the complete license before GitHub publication or public deployment.

## Assets and fonts

No remote Stitch demonstration images are bundled as application assets. The application displays actual uploaded images only. The original reference HTML retains its original external URLs for provenance, but production templates do not request them. Fonts are Inter/Arial/system fallbacks; no font binaries were downloaded or redistributed. No icons or generated illustrations are used.

The Ultralytics [bus example image](https://github.com/ultralytics/ultralytics/blob/main/ultralytics/assets/bus.jpg) was downloaded only into ignored `.tmp/` for real inference verification. It is not a committed product asset; do not assume separate unrestricted image rights. The blank test PNG was generated locally. Test/demo uploads and results remain ignored.

## Transitive dependencies

[DEPENDENCY_LICENSES.md](docs/DEPENDENCY_LICENSES.md) records the installed Python distribution metadata and npm build-package licenses. Libraries are used unmodified; transitive packages provide HTTP, numerical, serialization, timezone, platform and build support. Preserve each package's full notices if redistributing binaries, including NumPy/OpenCV/PyTorch bundled dependencies.
