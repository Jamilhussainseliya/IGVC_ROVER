# AegisDrive vision foundation v0.1

Phase 01 implements deterministic mock frames, local recorded input, camera discovery/selection, bounded camera workers, timing/validity contracts, FPS, PNG capture, video/timestamp sidecars and an OpenCV UI. No ROS, actuator interfaces, models, recognition, calibration algorithm, navigation or learning. Downstream directories remain reserved.

## Isolated environment and execution

Run from E:\IGVC_ROVER. `.venv-win/` has no system-site inheritance or user site. Verified Python is 3.14.7; preferred 3.12 was not installed. Dependencies are in the [Windows lock](../requirements/windows-phase01.lock.txt). Linux Python 3.12/V4L2 is not verified; keep its environment/lock separate.

Recreate with an already installed compatible interpreter (interpreter installation itself needs approval):

```powershell
python -m venv .venv-win
.\.venv-win\Scripts\python.exe -m pip install -r requirements/windows-phase01.lock.txt
.\.venv-win\Scripts\python.exe -B -m pytest -q
```

Only the project venv receives packages. Dependency downloads are development setup; the app does not fetch models or network assets. Packaging metadata is provided; editable installation/console-entry packaging was not separately tested. Verified invocation is module execution from the root:

```powershell
.\.venv-win\Scripts\python.exe -B -m perception_core --mode mock
.\.venv-win\Scripts\python.exe -B -m perception_core --list-cameras --backend dshow --max-devices 4
.\.venv-win\Scripts\python.exe -B -m perception_core --mode camera --source 0 --backend dshow
.\.venv-win\Scripts\python.exe -B -m perception_core --mode video --video data/recordings/your_clip.avi
.\.venv-win\Scripts\python.exe -B -m perception_core --mode mock --headless --max-frames 60 --record --save-frame --report data/runs/my_run.json
```

Use a new report filename. `--duration SECONDS` bounds a run, but a current native operation may consume its open/read deadline before that limit is checked again. `--unpaced` makes mock/video delivery FPS a processing-speed measure, not original sensor FPS. Camera tests are camera-only; no serial or controller interface exists.

## Configuration/backends

[vision.yaml](../config/vision.yaml) controls mode/source/backend, requested 640x480/30 FPS, reconnect budget/delay, invalid-frame threshold, deadlines, codec/container/encoding FPS, output paths and UI settings. Unknown/duplicate keys, invalid numbers, unsafe outputs, network URLs and motor enabling are rejected. Outputs stay under project data. CLI camera sources are a bounded index or /dev/videoN.

auto selects DirectShow on Windows and V4L2 on Linux. Explicit dshow/msmf/v4l2 are available. Registry availability does not establish device compatibility. The process-local MSMF hardware-transform startup option did not resolve this host's timeout; DirectShow passed. Discovery probes only the requested bounded index range and releases every probe. OS names are not assumed mapped to indices or a Logitech model.

## Preview/controls

Title: **AEGISDRIVE — VISION SYSTEM v0.1**. Displays mode/source, actual size, measured delivery FPS, host-read duration, frame counter, connection/recording/preview state and MOTOR OUTPUT: DISABLED. Window size is initialized for readability and remains resizable.

- Q quits and releases camera/worker/writer/window.
- S saves the displayed PNG plus provenance JSON.
- R starts/stops a uniquely named recording; no-op before the first valid frame.
- P freezes/resumes preview while acquisition and recording continue.
- H toggles controls.

## Timing/failure semantics

Camera time is HOST_RECEIPT_UTC, not verified exposure time. receipt_monotonic_ns and read_duration_ms measure host delivery/read including worker transfer. Exposure latency remains unknown. Video also carries media PTS; mock time is synthetic. Requested/reported FPS remains distinct from measured delivery FPS.

Recordings use constant encoding FPS plus per-frame JSONL timestamps. Irregular delivery is not claimed to preserve wall-clock duration in the container. Frame-size changes stop recording without silent resizing. Existing files are never replaced. Media remain ignored by Git; validation manifests/checksums are tracked.

Native camera open/read calls run in an isolated worker with deadlines and bounded cleanup. Reconnects use a lifetime budget (initial attempt plus retries); valid frames do not renew it. Invalid frames are not reused; EOF and premature decode failure are explicit. Imports open no devices/UI and do not require ROS. [Portable contract](../docs/interfaces/perception_contracts.md).

## Verification limits

49 automated cases pass; live source 0/DirectShow worked at 640x480/~30 FPS. Artifact decoding, UI controls/title and cleanup were checked. OS inventory lists Integrated Webcam; Logitech remains BLOCKED. Physical unplug/replug, Linux V4L2, Python 3.12 and ROS adapters remain NOT RUN. See [Phase 01 report](../docs/verification/phase01_report.md).
