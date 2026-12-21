# Third-party license notices for BlurGPT distribution

Before attaching a public `BlurGPT-Setup.exe` (or any frozen binary that redistributes third-party runtimes) to a GitHub Release, include appropriate license notices for the components that are bundled.

This file is a checklist / starting point. It is not a substitute for the actual license texts, which must be reviewed and included in the installer or alongside the application (for example under `{app}\licenses\` or shown via Inno Setup `LicenseFile` / `InfoBeforeFile`).

## Components that typically require notices

| Component | Typical source | Notes for BlurGPT packaging |
|-----------|----------------|-----------------------------|
| Python runtime | python.org | Bundled by PyInstaller. Include Python license. |
| PyTorch | pytorch.org | CUDA builds redistribute NVIDIA components; follow PyTorch and NVIDIA redistribution terms. |
| PySide6 / Qt | qt.io / Riverbank | LGPL / commercial options; ensure compliance for dynamic linking or provide source offer if required. |
| OpenCV | opencv.org | Apache-2.0 (or other) — include notice. |
| Ultralytics / YOLO | ultralytics.com | AGPL-3.0 or commercial; confirm the license that applies to the detection model and runtime used. |
| FFmpeg | ffmpeg.org | If a binary is bundled, include its license (often LGPL or GPL depending on build flags) and any patent-related notices. Prefer a build whose license is compatible with the distribution model. See the manual obtainment process in `docs/packaging.md`. |
| NVIDIA CUDA / NVENC runtimes | developer.nvidia.com | If redistributed with the CUDA PyTorch wheel or a custom FFmpeg, follow NVIDIA redistribution rules. |

## Recommended layout in the installer

1. Collect the exact license texts (or short notices + URLs) for every redistributed binary and major library.
2. Place them under a `licenses/` directory next to `BlurGPT.exe` (or in the Inno Setup `[Files]` section).
3. Optionally set `LicenseFile=packaging\LICENSE.txt` (or an RTF) in `BlurGPT.iss` so the user sees a summary during installation.
4. Document in the release notes which components are included and where their licenses can be found.

## Status

- Starter checklist created 2026-12-19.
- Manual reproducible process for obtaining a suitable FFmpeg binary is now documented in `docs/packaging.md` (2026-12-20).
- A short installer-visible summary is now wired as `LicenseFile=LICENSE.txt` in `packaging/BlurGPT.iss` (2026-12-21). The file is also copied next to the executable.
- Actual full license texts are **not** yet bundled under `{app}\licenses\`.
- Clean-machine validation remains open for #121.

Related: #121 #29 #23.
