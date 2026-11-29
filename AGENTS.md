# AegisDrive agent instructions

## Authorized scope and phase gates

The current authorized work is Phase 01 camera/recorded/mock vision foundations, tests, documentation and a local commit. Physical webcam access is authorized for camera-only tests. The user deferred Linux installation: preserve the existing Ubuntu 26.04 WSL distribution. No other robot hardware, motor commands, PID, navigation, SLAM/Nav2, learning or model downloads are authorized. Stop after the Phase 01 report and commit; Phase 02 requires further approval. Phase 00 restrictions remain the historical baseline and all independent safety rules remain in force.

The user's instructions take precedence over repository guidance. Preserve existing work. Do not overwrite or delete existing files without approval. Inspect the workspace and Git status before changes. Keep changes attributable and reviewable.

## Mandatory engineering rules

1. Never fabricate results or report plans, mocks, simulation or replay as physical verification.
2. Do not invent pinouts, ratings, calibration or capabilities. Link unknowns to an engineering decision.
3. Never connect to hardware or activate physical motors without explicit authorization for that scope. Phase 00 prohibits hardware connections and all actuation.
4. Never bypass emergency stop, watchdog, safety permits, command expiry or readiness checks.
5. Complete and verify each phase before progression. Report PASS, FAIL, BLOCKED and NOT RUN accurately.
6. Prioritize the five PoC tasks. Finale capabilities and optional reinforcement learning must not delay PoC.
7. Do not assume continuous guiding lines, predefined maps or known obstacle positions. A mission must still define a goal or route semantics.
8. All hardware specifications remain provisional until the actual assembly is verified. Manufacturer documentation is not physical verification.
9. Report errors, blockers, assumptions and unresolved decisions. A failed inspection is not proof that software or hardware is absent.
10. Do not install operating systems, ROS 2, dependencies or models, modify system Python packages or create operational firmware under Phase 00 authorization.

## Architecture and tracks

Track A owns Linux/ROS foundations, HAL, safety, protocol, sensors, simulation, localization, motor control and navigation. Track B owns ROS-independent vision under `perception_core/`. ROS adapters depend on the core; the core must not import ROS or open devices at import time. Only acquisition/debug foundations are authorized in Phase 01; downstream vision algorithms remain reserved.

Retain Ubuntu 24.04 LTS, ROS 2 Jazzy, Gazebo Harmonic, Raspberry Pi 5, Logitech USB webcam, ros2_control and independent safety. Preserve mock, simulation, replay and hardware boundaries. Keep Windows and Linux environments separate. Do not assume Python 3.14 support. Track A uses the Linux ROS-compatible Python 3.12 baseline.

## Safety and contracts

Use SI units, REP 103/105 frames, acquisition timestamps, bounded freshness, explicit validity and calibrated covariance. Unknown emergency-stop state inhibits motion. Safety is a separate process; MCU command/permit watchdogs use local monotonic time. Boot, reconnect, emergency-stop release and watchdog faults never silently rearm. Safe stopping/holding on slopes requires physical verification.

Simulator ground truth is evaluation-only. Replay stays disconnected from physical actuators. A servo command is not a confirmed grasp. Monocular free-space output is not guaranteed safe terrain or edge detection.

## Evidence and verification

Evidence classes: DOCUMENT, MOCK, SIMULATION, REPLAY, PHYSICAL. Report statuses: PASS, FAIL, BLOCKED, NOT RUN. Record date, run ID, source revision/hashes, backend, configuration, procedure, thresholds and evidence. Requirements are defined in REQUIREMENTS.md; mappings in docs/verification/requirements_to_tests.csv; test definitions in docs/verification/test_catalog.yaml; decisions in docs/decisions/register.yaml. Keep IDs consistent.

`tools/validate_phase00.py` is a historical Phase 00-only audit; it intentionally rejects the now-authorized vision implementation and is not the current regression command. Run `.venv-win/Scripts/python.exe -B -m pytest` from the root for current mock/video-only tests. Do not open a physical camera in the automated suite. Reserved ROS packages and firmware still contain documentation only. No test certifies physical robot readiness.

Use Git identity only when already configured. Never invent identity. Do not push without explicit instruction. No subagent delegation is required by this file.
