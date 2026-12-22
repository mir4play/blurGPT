# Portable Windows packaging readiness

Notes for a future packaged/portable Windows GUI build of BlurGPT (so end users do not need a full Python + CUDA environment to run the desktop app).

## Current support (already in tree)

`core/paths.py` already distinguishes development vs frozen execution:

- `application_root()` uses `Path(sys.executable).parent` when `sys.frozen` is true (PyInstaller-style).
- Writable runtime directories (`input/`, `output/`, `processing/`, `temp/`, `input_archive/`, `input_error/`, `input_removed/`, `logs/`, `config/`) are resolved relative to `data_root()`.
- Bundled assets (`models/`, `ffmpeg/`) stay next to `application_root()`.
- `resolve_ffmpeg()` prefers a bundled `ffmpeg/ffmpeg.exe` next to the executable, then falls back to PATH.

This keeps a portable layout predictable and avoids depending on the current working directory.

### Data-directory policy (installer readiness)

By default `data_root()` equals `application_root()` (portable / development layout preserved).

Set `BLURGPT_USER_DATA=1` (or `true`/`yes`/`on`) to redirect writable directories to a per-user location:

- Windows: `%APPDATA%\BlurGPT`
- Other platforms: `~/.local/share/BlurGPT`

Future conventional installer builds (Program Files) will set this automatically when the executable directory is not writable. Upgrades and uninstalls must never delete user videos, outputs, settings, or logs under the user-data root.

## How to produce a local frozen build

A starter PyInstaller spec is in the repository root: `blurGPT.spec` (added in #49).

On a Windows machine with the project dependencies installed (PySide6, torch+CUDA, ultralytics, opencv-python, etc.):

```bat
pyinstaller blurGPT.spec
```

This produces `dist/BlurGPT/` (onedir by default).

**Conditional bundling (2026-12-17):** if `models/blurGPT.pt` or `ffmpeg/ffmpeg.exe` (or `ffmpeg`) exist next to the spec at build time, they are automatically included in the onedir. Builds without those files remain unchanged (safe for CI / source-only). After a successful build that included them, the assets appear under `dist/BlurGPT/models/` and `dist/BlurGPT/ffmpeg/` and no manual copy is required for those items.

If the files were not present at build time, place them next to `BlurGPT.exe` before running:

- `models/blurGPT.pt` (required at runtime)
- Optionally `ffmpeg/ffmpeg.exe` (preferred over PATH; CUDA/NVENC build recommended)

The app will create `config/`, `input/`, `output/`, etc. at runtime next to the executable (or under the user-data root if `BLURGPT_USER_DATA=1`). See the suggested layout below.

Switch the spec to onefile by adjusting the `EXE`/`COLLECT` sections if a single-file binary is preferred (startup may be slower).

## Suggested portable layout (for a future build)

```text
BlurGPT/
├── BlurGPT.exe          # frozen GUI entry (gui.py)
├── models/
│   └── blurGPT.pt
├── ffmpeg/
│   └── ffmpeg.exe       # optional; or rely on system PATH
├── config/              # created at runtime (settings.json)
├── input/
├── output/
├── processing/
├── temp/
├── input_archive/
├── input_error/
├── input_removed/
└── logs/
```

Place the YOLO model and (optionally) a CUDA-enabled FFmpeg with NVENC next to the exe (or let the spec bundle them). The app will create the other directories as needed.

## Checklist before a testable frozen build

- [x] Starter PyInstaller spec (`blurGPT.spec`) present.
- [x] Confirm `sys.frozen` path resolution works under PyInstaller on Windows.
- [x] Bundle or document the YOLO model (`models/blurGPT.pt`) — model placed in the required `models/` folder next to the executable (or auto-bundled if present at build).
- [x] Decide FFmpeg strategy: bundled `ffmpeg.exe` with `h264_nvenc`, or require it on PATH — the tested environment detected FFmpeg/NVENC.
- [x] Verify the PyTorch runtime dependencies in the tested NVIDIA/CUDA environment. The default profile selected CUDA device 0 and NVENC. CPU-only frozen packaging/runtime remains unvalidated and requires selecting OpenCV / `mp4v` encoding.
- [x] Smoke-test on 2026-11-05: GUI started without a console window; model loaded from `models/`; CUDA and FFmpeg/NVENC were detected; cancellation/error handling and settings persistence passed; a short input video was processed and the output video was created successfully with blur.
- [x] Confirm settings persist in `config/settings.json` next to the exe.
- [ ] Document any antivirus/false-positive notes for the frozen binary.

## Next steps for a conventional Windows installer (#121)

The opt-in per-user data root is implemented. Conditional bundling of the model and FFmpeg is now in the spec (when files exist at build time).

A starter Inno Setup script is available at `packaging/BlurGPT.iss`.

Remaining work for a user-friendly installer:

1. ~~Update `blurGPT.spec` to bundle the default model and a suitable FFmpeg binary~~ (conditional inclusion done). Manual reproducible obtainment process documented below.
2. Refine the Inno Setup script (`packaging/BlurGPT.iss`) — currently sets `BLURGPT_USER_DATA=1`, creates Start Menu shortcut, displays a short license summary (`LicenseFile=LICENSE.txt`), copies `packaging/licenses/` into `{app}\licenses\` when populated, and leaves user data untouched on uninstall. Still needs: full third-party license texts under `licenses/` (see `docs/THIRD_PARTY_LICENSES.md` and `packaging/licenses/README.md`), version bumping coordination, optional desktop icon polish, and clean-machine validation.
3. Include third-party license notices for redistributed components (PyTorch, PySide6, OpenCV, FFmpeg, etc.). Checklist: [`docs/THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md). Short summary is now shown during install; full texts pending (place under `packaging/licenses/`).
4. Validate install / first-launch / processing / upgrade / uninstall on a clean Windows machine (no Python, no dev tools).
5. Attach the installer to a versioned GitHub Release after release gates in #29 are met.

To produce the installer locally (Windows + Inno Setup):

```bat
pyinstaller blurGPT.spec
iscc packaging\BlurGPT.iss
```

Output: `packaging/Output/BlurGPT-Setup.exe` (or the OutputDir configured in the script).

Keep the existing portable workflow available for maintainers. Coordinate any backend-specific packages with #61.

## Status

**Windows frozen-build smoke-test passed (2026-11-05).**

The starter PyInstaller spec (`blurGPT.spec`) and these notes are on `main`. The onedir executable was rebuilt and manually smoke-tested on Windows on 2026-11-05. A developer with the development environment can reproduce the build with:

```bat
pyinstaller blurGPT.spec
```

then place `models/blurGPT.pt` (and optionally `ffmpeg/ffmpeg.exe`) next to `dist/BlurGPT/BlurGPT.exe` if they were not present at build time, and launch the GUI.

Console suppression for FFmpeg child processes (CREATE_NO_WINDOW / equivalent) is integrated on `main` (#64 processing, #76 preflight). The frozen smoke-test confirmed that no console window appears and that a short video produces a valid blurred output. Issue #59 can be closed based on this acceptance test.

The GitHub Actions workflow also runs the settings/preflight, benchmark, and FFmpeg writer regression test modules on `windows-latest`. This exercises the test suite on a real Windows Python runner, but it does not build or launch the PyInstaller executable, load the YOLO model, or validate a real FFmpeg/NVENC session. The frozen GUI smoke-test checklist above was completed manually on 2026-11-05; CI still does not build or launch the PyInstaller executable or validate a real FFmpeg/NVENC session.

No frozen binary is produced by CI yet. When a pre-built portable package is available it will be announced on #14 / #23. Do not bump version or tag until a real release milestone is validated on `main` (see #29).

Related: #14 (GUI backlog), #23 (handoff), #29 (release gates), #59 (frozen console confirmation), #121 (Windows installer).

## Obtaining a suitable FFmpeg binary for release builds

For a self-contained Windows/NVIDIA installer the preferred path is a CUDA/NVENC-capable `ffmpeg.exe` bundled under `ffmpeg/`.

### Recommended source (manual, for now)

1. Download a recent Windows GPL build that includes NVENC from a trusted distributor, for example:
   - Official FFmpeg Windows builds: https://www.gyan.dev/ffmpeg/builds/ (prefer the `ffmpeg-release-essentials.zip` or a full build that lists `h264_nvenc`).
   - Or the builds listed at https://ffmpeg.org/download.html#build-windows .
2. Extract `ffmpeg.exe` (and optionally `ffprobe.exe`).
3. Place it at `ffmpeg/ffmpeg.exe` in the repository root **before** running `pyinstaller blurGPT.spec`.
4. The spec will then include it automatically under `dist/BlurGPT/ffmpeg/`.

Verify NVENC support after extraction:

```bat
ffmpeg.exe -encoders | findstr nvenc
```

You should see `h264_nvenc` (and ideally `hevc_nvenc`).

### Notes

- Do **not** commit binary FFmpeg files to the git repository (size + licensing).
- For CI/release automation a future step can pin a known-good download URL + SHA256 and fetch it during the packaging workflow.
- The app falls back to a system `ffmpeg` on PATH if no bundled copy is present (`resolve_ffmpeg()`).
- Coordinate any non-NVIDIA FFmpeg variants with #61 (CPU/OpenCV fallback already exists).

This step completes the “reproducible way to obtain a suitable FFmpeg binary” item listed in the Next steps for #121.
