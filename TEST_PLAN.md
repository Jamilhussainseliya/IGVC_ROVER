# Test and verification plan

## Status and evidence

Phase 01 current results: 49 mock/local-video automated cases pass; source 0/DirectShow, capture/recording and the live UI were tested. MSMF timed out and Logitech identity is unverified. Track A installation is deferred. See [Phase 01 evidence](docs/verification/phase01_report.md) and [JUnit](docs/verification/phase01_pytest.xml). Tests open no real devices and precede physical camera probes. Physical unplug, Linux V4L2 and ROS tests remain NOT RUN.

Phase 00 executes DOCUMENT checks only. Robot unit/integration tests, vision evaluation, ROS builds, simulation, replay and physical tests are NOT RUN. The validator does not certify hardware readiness.

Evidence classes: DOCUMENT, MOCK, SIMULATION, REPLAY, PHYSICAL. Result statuses: PASS, FAIL, BLOCKED, NOT RUN. The [catalog](docs/verification/test_catalog.yaml) defines planned tests; the [matrix](docs/verification/requirements_to_tests.csv) maps requirements to them. Definitions do not assert execution.

Each runtime record must include test ID, requirement IDs, date/time zone, operator/authorization where applicable, run ID, source revision/config hashes, backend, fixture/calibration/model IDs, preconditions, frozen thresholds, expected/actual behavior, metrics, artifacts and status. Simulation must record seeds/model limitations. Physical records require actual device/revision, wiring, geometry, payload and approved operating limits.

## Phase 00 checks

T00-001 checks root files, required directories and 15 documentation-only package reservations. T00-002 checks requirement/test/decision IDs and complete mappings. T00-003 parses YAML with duplicate-key rejection, validates disabled profiles and null physical values, and runs in-memory negative configuration probes. T00-004 checks local Markdown links, decision references, required track/phase tokens and Python validator syntax. T00-005 checks repository/identity/commit outcome externally using Git. T00-006 records scope compliance and stop-before-Phase-01 review.

The historical tools/validate_phase00.py applies to the Phase 00-only scaffold, not the authorized vision implementation. Its archived JSON remains historical evidence. Current regression command: `.venv-win/Scripts/python.exe -B -m pytest -q`. tools/verify_vision_artifacts.py independently decodes local saved artifacts and compares frame counts with sidecars. Neither current tool opens real cameras.

## Future test layers

- Unit: kinematics, encoder conversion/reset, validity/freshness, mission transitions, calibration transforms, portable vision contracts and protocol parsing. Use fake monotonic clocks and bounded data.
- Integration: command-source ownership, lifecycle, ROS message/QoS/TF consistency, permit expiry, replay isolation, adapter parity and cancellation. Inject process and transport failures.
- Replay: frozen sensor/video fixtures with source/calibration IDs, held-out evaluation, deterministic behavior and EOF/missing-data handling.
- Simulation: straight stops, terrain, static avoidance/recovery and parking before Finale structures/dynamic agents. Unknown map/obstacle placement and changing textures are included.
- Physical: approved sensor bench, emergency stop, motor commissioning, worst-case stopping/holding and PoC acceptance; later edge, payload and Finale qualification.

## Mandatory safety fault scenarios

Lost/stale command; stale safety permit; supervisor death; controller/gateway death; encoder loss; corrupt/duplicate/reordered packet; MCU reboot; reconnect; invalid clock/future timestamp; unknown emergency-stop state; emergency-stop activation/release; stale lidar/IMU; invalid configuration; excessive tilt; blocked route; dynamic obstacle; camera loss where vision is required. No heartbeat may renew expired drive intent. No unsafe command source may bypass the final gate. Verify physical stop/hold behavior separately from deadline detection.

Physical disconnect/power-loss tests need an approved procedure; no assumption that de-energizing safely holds an incline or an object.

## Vision evaluation

Split data by capture session/location where possible to avoid adjacent-frame leakage. Freeze classes and per-class recall/false-positive/latency thresholds before evaluation. Include shadows, glare, blur, texture, partial/absent markings, occlusion, unknown signs, camera motion and ambiguous cues. Calibration uses held-out reprojection checks and resolution matching. Unknown depth/pose stays invalid; confidence alone does not establish traversability. Grasp confirmation is independent of vision/servo intent.

## Acceptance and regression

PLANS.md defines every phase gate and proposed PoC motion tolerances. Runtime metrics not yet specified are blocking decisions before that phase, not automatic passes. Archive reproducible evidence and failures. Run checks appropriate to changed behavior, then stop after required checks pass. Do not advance with an unresolved required gate. Endurance qualification includes offline cold boot, thermal/resource/storage behavior and ten complete missions.
