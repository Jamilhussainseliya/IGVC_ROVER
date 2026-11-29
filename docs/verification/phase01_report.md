# Phase 01 verification and acceptance report

Date: 2026-11-26 (Asia/Calcutta). Workspace: E:\IGVC_ROVER. Baseline: c036e91a68b57b34471ef199940dcb4b49f2e6ae on main, initially clean.

**Track B available-camera foundation: PASS. Full Phase 01 gate: BLOCKED.** Target Ubuntu 24.04/Jazzy/Harmonic installation is explicitly user-deferred; actual Logitech verification is unavailable. MSMF camera tests FAIL on this device; DirectShow passes. These incomplete criteria are retained in the commit and no Phase 02 work is started.

## 1. Environment inspection

WSL inspection succeeded outside sandbox after initial service-access denial. WSL 3.0.5.0/kernel 6.18.58.1-1 has one WSL2 distribution named Ubuntu, actually Ubuntu 26.04.1 LTS/x86_64, Python 3.14.4 and /usr/bin/git. cmake/ninja/gcc/g++/colcon/ros2/gz were not found in that shell; /opt/ros is absent. No distribution was installed, upgraded, removed or configured.

Windows remains Windows 10 Pro 22H2/x64 with PowerShell 7.6.9. Only Python 3.14.7 is registered. Python 3.12 was preferred but unavailable. The isolated .venv-win uses Python 3.14.7, no system-site packages or user site, OpenCV distribution 5.1.0.95 (cv2 reports 5.1.0), NumPy 2.5.5, PyYAML 6.0.4 and pytest 9.2.0. Binary wheels/imports/tests and pip check passed. Original system OpenCV 5.0.0.93, NumPy 2.5.2 and PyYAML 6.0.3 remained unchanged. This verifies the selected Windows environment, not untested Python/OS combinations.

[Environment manifest](phase01_environment.json), [Windows lock](../../requirements/windows-phase01.lock.txt). Linux/Windows environments remain separate. Packaging metadata exists; editable install/console entry point was not separately tested.

## 2. Files created and modified

The current source/documentation tree contains 118 files, excluding Git internals and ignored local environment/media/cache contents. This phase creates 43 source/evidence files and modifies 20 existing tracked files. It deletes no pre-existing file. A rejected documentation patch made no changes before correction.

Modified:

- `.gitignore`
- `AGENTS.md`
- `ARCHITECTURE.md`
- `DEVELOPMENT_LOG.md`
- `HARDWARE.md`
- `PLANS.md`
- `README.md`
- `REQUIREMENTS.md`
- `TEST_PLAN.md`
- `config/README.md`
- `data/README.md`
- `docs/decisions/README.md`
- `docs/interfaces/configuration.md`
- `docs/interfaces/perception_contracts.md`
- `docs/verification/README.md`
- `perception_core/README.md`
- `perception_core/acquisition/README.md`
- `perception_core/contracts/README.md`
- `tests/README.md`
- `tools/README.md`

Created:

- `config/vision.yaml`
- `data/captures/.gitkeep`
- `docs/decisions/phase01_updates.md`
- `docs/verification/phase01_artifacts.json`
- `docs/verification/phase01_camera_dshow.json`
- `docs/verification/phase01_camera_inventory.json`
- `docs/verification/phase01_camera_msmf.json`
- `docs/verification/phase01_camera_msmf_recheck.json`
- `docs/verification/phase01_environment.json`
- `docs/verification/phase01_mock.json`
- `docs/verification/phase01_mock_preview.json`
- `docs/verification/phase01_preview.json`
- `docs/verification/phase01_preview_final.json`
- `docs/verification/phase01_pytest.xml`
- `docs/verification/phase01_pytest_initial.xml`
- `docs/verification/phase01_replay.json`
- `docs/verification/phase01_report.md`
- `docs/verification/phase01_scope_checks.json`
- `docs/verification/phase01_traceability.csv`
- `docs/verification/phase01_tree.txt`
- `perception_core/__init__.py`
- `perception_core/__main__.py`
- `perception_core/acquisition/__init__.py`
- `perception_core/acquisition/device.py`
- `perception_core/acquisition/discovery.py`
- `perception_core/acquisition/sources.py`
- `perception_core/app.py`
- `perception_core/config.py`
- `perception_core/contracts/__init__.py`
- `perception_core/debug.py`
- `perception_core/metrics.py`
- `perception_core/recording.py`
- `perception_core/session.py`
- `pyproject.toml`
- `requirements/vision.txt`
- `requirements/windows-phase01.lock.txt`
- `tests/integration/vision/test_pipeline.py`
- `tests/unit/vision/conftest.py`
- `tests/unit/vision/test_cli_discovery.py`
- `tests/unit/vision/test_contracts_config.py`
- `tests/unit/vision/test_recording_session.py`
- `tests/unit/vision/test_sources_metrics.py`
- `tools/verify_vision_artifacts.py`

## 3. Updated tree

[Complete updated source/documentation tree](phase01_tree.txt). .venv-win and generated data remain local/ignored; their thousands of package/cache files are summarized, not presented as source. The media manifest lists actual captures/recordings without embedding personal imagery in Git.

```text
E:\IGVC_ROVER\ (source/documentation tree; generated media/cache contents omitted)
|-- .git [metadata omitted]
|-- .gitignore
|-- .venv-win [local isolated environment; ignored contents omitted]
|-- AGENTS.md
|-- ARCHITECTURE.md
|-- config/
|   |-- common.yaml
|   |-- profiles/
|   |   |-- hardware.yaml
|   |   |-- mock.yaml
|   |   |-- replay.yaml
|   |   `-- sim.yaml
|   |-- README.md
|   `-- vision.yaml
|-- data/
|   |-- calibration/
|   |   `-- .gitkeep
|   |-- captures/
|   |   `-- .gitkeep
|   |-- maps/
|   |   `-- .gitkeep
|   |-- models/
|   |   `-- .gitkeep
|   |-- README.md
|   |-- recordings/
|   |   `-- .gitkeep
|   `-- runs/
|       `-- .gitkeep
|-- DEVELOPMENT_LOG.md
|-- docs/
|   |-- competition/
|   |   `-- README.md
|   |-- decisions/
|   |   |-- phase01_updates.md
|   |   |-- README.md
|   |   `-- register.yaml
|   |-- interfaces/
|   |   |-- configuration.md
|   |   |-- controller_protocol.md
|   |   |-- perception_contracts.md
|   |   |-- README.md
|   |   |-- ros_contracts.md
|   |   `-- sensors.md
|   `-- verification/
|       |-- environment_2026-11-26.md
|       |-- phase00_report.md
|       |-- phase00_validation.json
|       |-- phase01_artifacts.json
|       |-- phase01_camera_dshow.json
|       |-- phase01_camera_inventory.json
|       |-- phase01_camera_msmf.json
|       |-- phase01_camera_msmf_recheck.json
|       |-- phase01_environment.json
|       |-- phase01_mock.json
|       |-- phase01_mock_preview.json
|       |-- phase01_preview.json
|       |-- phase01_preview_final.json
|       |-- phase01_pytest.xml
|       |-- phase01_pytest_initial.xml
|       |-- phase01_replay.json
|       |-- phase01_report.md
|       |-- phase01_scope_checks.json
|       |-- phase01_traceability.csv
|       |-- phase01_tree.txt
|       |-- project_tree.txt
|       |-- README.md
|       |-- requirements_to_tests.csv
|       `-- test_catalog.yaml
|-- firmware/
|   `-- README.md
|-- HARDWARE.md
|-- perception_core/
|   |-- __init__.py
|   |-- __main__.py
|   |-- acquisition/
|   |   |-- __init__.py
|   |   |-- device.py
|   |   |-- discovery.py
|   |   |-- README.md
|   |   `-- sources.py
|   |-- app.py
|   |-- calibration/
|   |   `-- README.md
|   |-- config.py
|   |-- contracts/
|   |   |-- __init__.py
|   |   `-- README.md
|   |-- debug.py
|   |-- dynamic_obstacles/
|   |   `-- README.md
|   |-- fiducials/
|   |   `-- README.md
|   |-- metrics.py
|   |-- objects/
|   |   `-- README.md
|   |-- parking/
|   |   `-- README.md
|   |-- preprocessing/
|   |   `-- README.md
|   |-- README.md
|   |-- recording.py
|   |-- session.py
|   |-- traffic/
|   |   `-- README.md
|   `-- traversability/
|       `-- README.md
|-- PLANS.md
|-- pyproject.toml
|-- README.md
|-- requirements/
|   |-- vision.txt
|   `-- windows-phase01.lock.txt
|-- REQUIREMENTS.md
|-- ros2_ws/
|   `-- src/
|       |-- aegis_bringup/
|       |   `-- README.md
|       |-- aegis_control/
|       |   `-- README.md
|       |-- aegis_description/
|       |   `-- README.md
|       |-- aegis_diagnostics/
|       |   `-- README.md
|       |-- aegis_hardware/
|       |   `-- README.md
|       |-- aegis_interfaces/
|       |   `-- README.md
|       |-- aegis_localization/
|       |   `-- README.md
|       |-- aegis_manipulation/
|       |   `-- README.md
|       |-- aegis_mission/
|       |   `-- README.md
|       |-- aegis_navigation/
|       |   `-- README.md
|       |-- aegis_perception/
|       |   `-- README.md
|       |-- aegis_safety/
|       |   `-- README.md
|       |-- aegis_sensors/
|       |   `-- README.md
|       |-- aegis_simulation/
|       |   `-- README.md
|       |-- aegis_test_support/
|       |   `-- README.md
|       `-- README.md
|-- simulation/
|   |-- README.md
|   |-- scenarios/
|   |   `-- .gitkeep
|   `-- worlds/
|       `-- .gitkeep
|-- TEST_PLAN.md
|-- tests/
|   |-- acceptance/
|   |   `-- .gitkeep
|   |-- fixtures/
|   |   `-- .gitkeep
|   |-- integration/
|   |   |-- .gitkeep
|   |   `-- vision/
|   |       `-- test_pipeline.py
|   |-- README.md
|   `-- unit/
|       |-- .gitkeep
|       `-- vision/
|           |-- conftest.py
|           |-- test_cli_discovery.py
|           |-- test_contracts_config.py
|           |-- test_recording_session.py
|           `-- test_sources_metrics.py
`-- tools/
    |-- README.md
    |-- validate_phase00.py
    `-- verify_vision_artifacts.py
```

## 4. Installation and execution commands

Executed for Windows (project venv only):

```powershell
python -B -m venv .venv-win
.\.venv-win\Scripts\python.exe -B -m ensurepip --upgrade --default-pip
.\.venv-win\Scripts\python.exe -B -m pip install --disable-pip-version-check --only-binary=:all: 'opencv-python>=4.10,<6' 'numpy>=2.1,<3' 'PyYAML>=6,<7' 'pytest>=8,<10'
.\.venv-win\Scripts\python.exe -B -m pip check
.\.venv-win\Scripts\python.exe -B -m pytest -q --junitxml=docs/verification/phase01_pytest.xml
```

Temporary files/cache were redirected to data/runs/phase01. Sandbox temporary-directory permission failures required authorized escalation for bootstrapping/tests; no administrator/system package installation was performed. Reproduction uses the pinned Windows lock, not an assumed globally installed dependency set.

Verified usage:

```powershell
.\.venv-win\Scripts\python.exe -B -m perception_core --mode mock
.\.venv-win\Scripts\python.exe -B -m perception_core --list-cameras --backend dshow --max-devices 4
.\.venv-win\Scripts\python.exe -B -m perception_core --mode camera --source 0 --backend dshow
.\.venv-win\Scripts\python.exe -B -m perception_core --mode video --video data/recordings/your_clip.avi
```

Bounded CLI runs used --headless/--duration/--max-frames/--record/--save-frame and unique --report paths; exact results/paths are retained in phase01_mock.json, phase01_replay.json, phase01_camera_dshow.json and preview reports. The example your_clip path is a placeholder; actual verified replay used the mock recording path from phase01_mock.json.

Proposed Track A command, explicitly **NOT EXECUTED / DEFERRED**:

```powershell
wsl --install --distribution Ubuntu-24.04 --no-launch
```

No ROS apt/repository commands were executed; a release-verified installation plan needs future approval.

## 5. Automated tests

**49 passed, zero failures/errors** in the final [JUnit report](phase01_pytest.xml). Tests precede physical camera access and use mocks/local video only. They cover valid/invalid frames, strict configuration including motor rejection and CLI overrides, deterministic mock timing/long sequences, missing/disconnected/stalled cameras, bounded retry intervals, local-video EOF/decode/unknown metadata, FPS clock reset, image provenance, recorder errors/size changes/state, pause/save/record/quit controls, cleanup and import isolation from ROS/serial/devices.

The initial 40-case report is retained separately; the expanded final suite is authoritative. There are 49 concrete test cases and 44 broader historical phase-test definitions; these are different counts. [Phase 01 acceptance traceability](phase01_traceability.csv) maps the current slices to existing requirement/catalog IDs without claiming whole robotics requirements have passed.

## 6. Actual camera verification

DirectShow source 0 opens and delivers valid BGR frames. OS inventory reports one Integrated Webcam (USB identity in the inventory JSON); names are not assumed mapped to OpenCV indices. No Logitech identity was found. Sources 1-3 did not open during bounded enumeration. [Inventory](phase01_camera_inventory.json).

Live preview displayed camera feed, source, actual size, delivery FPS, host-read duration, counter, connection/recording/preview states, controls and MOTOR OUTPUT: DISABLED. Q/S/R/P/H behavior and recording while preview was paused were checked. Windows Unicode title rendering was corrected and visually verified exactly as AEGISDRIVE — VISION SYSTEM v0.1. A final mock GUI checked readable initial sizing.

Logitech-specific model/formats, physical unplug/replug and Linux V4L2 are **NOT RUN/BLOCKED**. An available-camera success is not Logitech hardware verification.

## 7. Measured FPS, resolution and timing

| Run | Valid frames | Actual frame size | Measured delivery FPS | Mean host-read ms |
|---|---:|---|---:|---:|
| DirectShow headless | 180 | 640x480 | 30.0175 | 33.9690 |
| Final live GUI (auto -> DirectShow) | 1243 | 640x480 | 29.9261 | 26.6411 |
| Mock CLI | 60 | 640x480 | 29.6163 | 3.1861 |
| Recorded mock replay | 60 | 640x480 | 30.1066 | 1.7869 |

Requested size/FPS was 640x480 at 30. Backend-reported FPS was about 30.00003; it is distinct from measured delivery. Host read includes transfer/wait, not calibrated exposure latency. Exposure-to-receipt latency is unknown. Synthetic/replay numbers are not physical performance claims. [DirectShow run](phase01_camera_dshow.json), [final preview](phase01_preview_final.json).

## 8. Recording, capture and cleanup

All **seven media artifacts PASS** independent decode/checksum verification: three PNGs and four AVI videos, at 640x480. Encoded video counts 60 MOCK, 180 PHYSICAL, 24 PHYSICAL and 996 PHYSICAL match their per-frame JSONL sidecars. Encoding FPS is configured CFR 30; timestamps preserve irregular delivery and do not claim wall-clock-perfect container duration. PNGs carry source/timing/provenance JSON. Files stay under data/captures and data/recordings, ignored by Git. [Artifact verification](phase01_artifacts.json).

Sources, writers and windows close on EOF, exception, bounded limit and Q. Subsequent camera reopen succeeded; the final live window was absent after Q. Worker deadlines bound native calls, with cleanup/termination on timeout. Configured overall duration is checked between operations, so a current operation can overrun that limit by its bounded deadline/cleanup. Physical disconnect behavior was injected/tested in software; no unplug test was performed.

## 9. ROS status

**BLOCKED / installation user-deferred.** Existing Ubuntu is 26.04, not the approved 24.04 target, and Jazzy/Harmonic are unavailable in the inspected shell. ROS communication, colcon builds and mock ROS packages are NOT RUN. Existing ROS package reservations, robot YAML templates, safety design and firmware remain non-operational and unchanged. No unverified ROS package implementation is claimed.

## 10. Errors and blockers

- Initial sandbox WSL denial recovered through authorized read-only escalation.
- ensurepip temporary-directory permissions failed in system temp and workspace temp; authorized escalation recovered isolated setup. System packages were unchanged.
- MSMF open deadlines failed both initially and on process-local hardware-transform-option recheck. Both FAIL reports are retained: [initial](phase01_camera_msmf.json), [recheck](phase01_camera_msmf_recheck.json). DirectShow is the verified Windows default.
- Unicode title mojibake and tiny initial window were fixed and visually rechecked. A bounded earlier preview closed before a late UI snapshot; fresh selection was used.
- One multi-operation documentation patch was rejected atomically, then corrected to an update. No file was deleted.
- Existing Git LF/CRLF warnings do not imply a failed whitespace check; no line-ending system setting was changed.
- Final staged review found extra EOF blank lines in five new files (exit 2). They were removed without behavioral changes; the repeated staged whitespace check passed (exit 0).
- Ubuntu installation remains user-deferred; actual Logitech, Python 3.12/Linux, V4L2/ROS and physical unplug verification remain outstanding.

## 11. Acceptance status

| Criterion | Status |
|---|---|
| Isolated selected Windows environment, dependencies/imports | PASS |
| Automated mock/video suite and deterministic pipeline | PASS |
| Recorded video pipeline | PASS |
| Available-camera preview, actual FPS/size and UI controls | PASS |
| Saved capture/recording decode and cleanup | PASS |
| No actuator commands; motor output disabled | PASS (code/config/test/session review) |
| Linux/ROS status and errors documented | PASS |
| Target Linux/ROS functionality | BLOCKED (user deferred installation) |
| Actual Logitech webcam verification | BLOCKED (device identity unavailable) |
| MSMF on this available camera | FAIL (deadline exceeded) |
| Linux V4L2, target Python 3.12, ROS, physical unplug | NOT RUN |
| Navigation, PID, SLAM/Nav2, learning and robot hardware | NOT RUN / outside authorized scope |

Overall full Phase 01 gate remains **BLOCKED**; do not advance. Track B available-camera implementation and its applicable checks are complete. No emergency stop/watchdog mechanism was bypassed; no robot controller or actuator was contacted.

## 12. Git status and commit information

Configured author/committer identity was verified usable; none was invented. Branch main, baseline c036e91. All scoped source/docs/test evidence will be included in the local Phase 01 commit; raw recordings, images, cache and venv stay ignored. Commit subject documents incomplete gates: Phase 01 - Portable vision foundation; ROS and Logitech pending. The exact resulting hash and final clean/dirty state are reported in the chat after commit; `git log -1` identifies the commit containing this report without a self-referential hash. No remote push is authorized/performed.

[Scope/document checks](phase01_scope_checks.json) record syntax, links, preserved robot templates/reservations, source hashes and ignored media checks. Git whitespace checks passed before staging and are repeated on the final staged diff.

## 13. Recommended next step

First identify/connect the actual Logitech within camera-only authorization and rerun negotiated-format, preview and recording checks. Diagnose MSMF only if required; retain DirectShow as the verified option. When the user reauthorizes Track A installation, install a separate Ubuntu 24.04 distro, then review release-correct ROS/Jazzy commands and verify communication/build gates. Calibration/preprocessing require their own approved scope after remaining gates; do not begin Phase 02 automatically.

**Stop after this Phase 01 report and local commit; await further approval.**
