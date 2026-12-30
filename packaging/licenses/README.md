# Third-party licenses for BlurGPT distribution

Starter license notices for the main redistributed components are present in this directory.

## Files

- `Python.txt` — Python Software Foundation License notice
- `PyTorch.txt` — PyTorch / NVIDIA redistribution notice
- `PySide6-Qt.txt` — LGPL / Qt notice
- `OpenCV.txt` — Apache-2.0 notice
- `Ultralytics.txt` — AGPL / commercial notice for the YOLO runtime/model
- `FFmpeg.txt` — LGPL/GPL notice (when a binary is bundled)

The Inno Setup script (`packaging/BlurGPT.iss`) copies everything under `licenses/` into `{app}\licenses\` when the directory exists at build time.

A short summary is already shown via `LicenseFile=LICENSE.txt` during installation.

These are starter notices with links to official sources. Before a public release, review them against the exact versions bundled in the frozen build and replace or supplement with full license texts where required.

See `docs/THIRD_PARTY_LICENSES.md` for the full checklist.

Do not commit binary dependencies or large license archives unless required for redistribution compliance.
