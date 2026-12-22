# Third-party licenses for BlurGPT distribution

Place the full license texts for redistributed components in this directory before building a public installer.

## Expected files (examples)

- `Python.txt` or `PSF-LICENSE.txt` — Python Software Foundation License
- `PyTorch.txt` — PyTorch / NVIDIA redistribution terms
- `PySide6-Qt.txt` — LGPL / Qt notices (or commercial)
- `OpenCV.txt` — Apache-2.0
- `Ultralytics.txt` — AGPL-3.0 or applicable license for the YOLO runtime/model
- `FFmpeg.txt` — LGPL/GPL depending on the bundled build
- `NVIDIA-CUDA.txt` — if CUDA runtimes are redistributed

The Inno Setup script (`packaging/BlurGPT.iss`) will copy everything under `licenses/` into `{app}\licenses\` when the directory exists at build time.

A short summary is already shown via `LicenseFile=LICENSE.txt` during installation.

See `docs/THIRD_PARTY_LICENSES.md` for the full checklist.

Do not commit binary dependencies or large license archives unless required for redistribution compliance.
