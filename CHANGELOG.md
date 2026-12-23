# Changelog

All notable changes to this project will be documented in this file.

---

## [Unreleased]

**Main HEAD:** `2e9d7d0` (2026-12-22; Unreleased SHA refresh after licenses directory preparation).

- Packaging: starter Inno Setup script (`packaging/BlurGPT.iss`) for a conventional Windows installer. Installs the PyInstaller onedir, sets `BLURGPT_USER_DATA=1`, creates Start Menu shortcut, and leaves per-user data untouched on uninstall. Related to #121.
- Packaging: fixed AppId syntax in `packaging/BlurGPT.iss` (valid GUID) so installer identity is stable for upgrades. Related to #121.
- Packaging: `blurGPT.spec` now conditionally includes `models/blurGPT.pt` and a bundled `ffmpeg` binary when those files exist at build time. Builds without them remain unchanged. Related to #121.
- Packaging: opt-in per-user data root (`user_data_root()` / `data_root()`, `BLURGPT_USER_DATA=1`) so writable runtime directories can be separated from a non-writable Program Files install while preserving the current portable layout by default. Bundled assets stay next to the executable. Related to #121.
- Packaging: third-party license notice checklist (`docs/THIRD_PARTY_LICENSES.md`) for redistributed components before a public installer release. Related to #121.
- Packaging: documented a reproducible manual process for obtaining a CUDA/NVENC-capable FFmpeg binary for release builds (place `ffmpeg/ffmpeg.exe` before running the PyInstaller spec). Related to #121.
- Packaging: short installer license summary (`packaging/LICENSE.txt`) wired as `LicenseFile` in `BlurGPT.iss` and copied next to the executable. Full third-party texts still pending. Related to #121.
- Packaging: prepared `packaging/licenses/` directory (with README placeholder) and updated `BlurGPT.iss` to copy full license texts into `{app}\licenses\` when the directory is populated at build time. Related to #121.
- Tests: additional non-GPU edge cases for the PyTorch capability probe (zero device count, negative device count clamped to 0, dual CUDA+HIP version strings, XPU probe errors, device_count exception after is_available, non-callable device API, whitespace version strings normalized to None). Related to #61.
- GUI settings: clarified Device and Video encoder tooltips (CPU is explicit and independent of the encoder; OpenCV/mp4v is required on pure CPU systems). Related to #61.
- CPU preflight now reports a missing or unloadable PyTorch runtime before processing, without probing accelerator devices.
- GUI settings: added detection model selector (lists *.pt files from models/).
- Config hygiene: removed unused `SHOW_VIDEO`, `SAVE_VIDEO`, and `SHOW_REPORT` flags (they were never referenced by the runtime).
- Config hygiene: removed unused `CLASSES` dict (kept only as model-class documentation; runtime uses YOLO indices directly).
- Detection: removed unused `.w` / `.h` aliases (call sites use `.width` / `.height`).
- Windows CI source-runtime smoke for explicit CPU inference + OpenCV `mp4v` path (real repository model, BatchProcessor, JobManager; temp-isolated). Does not alter the NVIDIA CUDA/NVENC default path. See #61.

---

## [0.6.0] - 2026-11-05

### Added

- PySide6 desktop GUI with queue management, drag-and-drop, persistent settings, processing profiles (Recommended / Performance / Quality / Custom), finish/cancel summary dialog, and origin-aware Remove.
- Shared Qt-free `BatchProcessor` used by both CLI and GUI.
- CLI preflight and shared `resolve_ffmpeg()` helper.
- Settings/preflight automated tests and baseline CI (including Windows subprocess regression coverage).
- Starter PyInstaller spec (`blurGPT.spec`) and packaging notes for portable Windows frozen builds.
- Models directory initialization on GUI startup.
- Frozen console suppression for FFmpeg child processes (CREATE_NO_WINDOW).
- Non-mutating PyTorch backend capability detection.
- Richer local benchmark environment metadata.
- Explicit CPU inference routing tests.
- Community hardware compatibility feedback docs and hardware backend inventory.

### Fixed

- Removed the unsupported OpenCV HighGUI `cv2.destroyAllWindows()` cleanup call from the PySide6 video-processing release path; verified in the Windows frozen executable.
- NVENC cancel path no longer routes cancelled jobs to error folders.
- Queue safety: non-destructive Remove, duplicate-add protection, and per-file error handling on import.

### Changed

- Version bumped from 0.5.0 to 0.6.0.
- Windows frozen-build smoke test completed successfully on 2026-11-05 (GUI startup without console, model load, CUDA/FFmpeg/NVENC detection, short-video blur output, cancel/messaging/settings persistence).

### Documentation

- Packaging, architecture, GUI, and roadmap docs reconciled with the shipped GUI milestone and frozen-build readiness.

---

## [0.5.0] - 2026-09-06

### Added

- NVIDIA `h264_nvenc` hardware encoding path via FFmpeg (default when available).
- OpenCV `mp4v` kept as explicit fallback through `VIDEO_ENCODER = "opencv"`.
- NVENC quality (`VIDEO_NVENC_CQ`) and preset (`VIDEO_NVENC_PRESET`) in `config.py`.
- Structured per-job benchmark records in `logs/benchmarks.jsonl`.
- `JobManager.fail()`: failed jobs move to `input_error/`, partial temp outputs are removed, and a line is appended to `logs/errors.log`.
- Batch continues after a failed job instead of aborting.
- `Detector.reset()` so the YOLO model is loaded once per batch and reused across videos.

### Fixed

- MotionPredictor now applies `dw`/`dh` when interpolating bounding-box size between YOLO calls (previously only translation was applied).
- Motion matching is class-aware (same class only) and uses a distance threshold based on the previous box diagonal.
- Video I/O validates resolution and FPS before processing; writer/open failures raise clear errors.
- The configured YOLO model file is validated before detector initialization.
- `Detection` dataclass no longer declares duplicated `cx`/`cy`/`w`/`h` properties.

### Changed

- Processing statistics use `time.perf_counter()` and report the active encoder.
- Failed-job handling and detector reuse harden daily batch processing (~hours of Full HD video).

### Performance

- Encoding was identified as a major end-to-end cost after `DETECT_EVERY = 5`; NVENC targets that path.
- Subsequent real-world runs show substantial throughput variation by video and workload, so benchmark conclusions are recorded with their conditions rather than as universal FPS claims.

### Documentation

- README, architecture, performance and roadmap updated for NVENC, resilience, motion matching and current release scope.
- Audit backlog issues #5–#9 addressed in the release branch.

---

## [0.4.0] - 2026-08-05

### Added

- Motion prediction between YOLO detections.
- Internal motion vector calculation (`dx`, `dy`, `dw`, `dh`).
- Internal `Detection` class to decouple BlurGPT from Ultralytics.
- `MotionPredictor` module for linear interpolation between detections.
- Configurable `detect_every` option to reduce inference frequency.
- Project architecture documentation.
- Performance documentation.
- Development roadmap.

### Changed

- Detection pipeline refactored to use internal `Detection` objects.
- Pixelation pipeline updated to use the new detection abstraction.
- Motion prediction extracted into its own module.
- Default detection model updated to the new BlurGPT model.
- Detection pipeline optimized for reduced inference frequency.

### Performance

- Recommended configuration:
  - `detect_every = 5`
  - `imgsz = 640`
- Significantly reduced YOLO inference time.
- Improved overall processing speed while maintaining acceptable visual quality.

### Known Limitations

- Motion prediction depends on matching detections between consecutive inference frames.
- If detections change order, objects appear/disappear, or matching becomes ambiguous, temporary bounding-box jumps may occur.
- Future tracking improvements are planned to make temporal association more robust.

---

## [0.3.1] - 2026-07-22

### Added

- Batch processing.
- Automatic input folder scanning.
- JobManager module.
- Automatic input archive.
- Automatic failed input handling.
- Temporary output workflow.

### Changed

- Video processing now uses a job-based workflow.

---

## [0.3.0] - 2026-07-21

### Added

- Automated processing workflow.
- Project modularization.

---

## [0.2.0]

### Added

- Face detection.
- License plate detection.
- Pixelation.
- CUDA support.
- Statistics report.
- Progress bar.
