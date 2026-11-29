# Phased development plan

## Execution policy

Phase 00 is completed at baseline c036e91. Phase 01 camera/mock/recorded-input foundations, tests, documentation and a local commit are authorized. The user explicitly deferred a separate Ubuntu 24.04 installation; existing Ubuntu 26.04 is preserved. No ROS package implementation is claimed because the required environment is unavailable. Later phases require approval and passing required gates; Phase 02 is not authorized. Track B proceeds despite Track A blockers as expressly requested. Tables remain acceptance definitions; actual Phase 01 results are in docs/verification/phase01_report.md.

PoC takes priority over Finale, optional learning and unnecessary model complexity. No phase assumes guiding lines, a predefined map or known obstacle positions. Freeze physical thresholds, geometry and authorized test scope before execution. Passing a mock/simulation gate never closes a required physical gate.

## Track A — Core Robotics

| Phase | Work | Acceptance gate |
|---|---|---|
| 00 | Documentation, interfaces, decisions, templates and non-operational reservations | All requested artifacts; complete traceability; structural/configuration checks; local Git initialized; commit only with existing identity; report and stop. |
| 01 | Approved Ubuntu environment, ROS foundations and isolated development dependencies | Clean Linux colcon build and meaningful initial tests; ROS discovery/imports work; mock startup opens no hardware; dependency versions recorded. Pi/device readiness remains separately unverified. |
| 02 | HAL, proposed protocol, independent safety supervisor and watchdog model | Fake-clock/fault tests cover lost commands/permits, corrupt/reordered packets, reboot, unknown emergency stop and sensor timeout; bounded inhibition and no silent rearming. |
| 03 | Sensor contracts, recorded input and localization integration | Deterministic mock/replay output; valid units/frames/time/covariance; sensor loss detected; one TF authority per edge; no ground-truth leakage. Physical sensor claims remain NOT RUN. |
| 04 | Gazebo/control baseline and PoC scenarios | Six-wheel candidate model and sensor/control interfaces run reproducibly; seeded tests pass; model limitations and steering assumption explicit. |
| 05 | Verified Pi/sensors and controlled physical motor commissioning | Close applicable hardware decisions; verify emergency stop before powered commands; explicit hardware/test authorization; per-wheel direction/encoder feedback, MCU watchdog and reconnect behavior physically measured. |
| 06 | Straight autonomous navigation and accurate stopping | Proposed ten 5 m runs: each longitudinal stop error <=0.10 m, lateral error <=0.10 m and heading error <=5 degrees; measured stopping envelope supports approved speed. Relative goals/online sensing require no prior map. |
| 07 | Ramp and uneven-terrain capability | Ten successful traversals per approved terrain profile/payload without contact, rollover or uncontrolled rollback; stop/hold and tilt response verified. Freeze actual incline/roughness first. |
| 08 | Static obstacles, turns and path recovery | Ten consecutive passes per approved obstacle/left/right scenario; no contact; measured clearance preserved; recover route within approved time/distance; unreachable goals terminate safely. |
| 09 | Traffic response and controlled parking; PoC release | B04/B05 and their B09 integration slices pass; sign metrics frozen on held-out data; unknown cues use defined safe response; proposed ten parks <=0.10 m and <=5 degrees; all five PoC tasks physically demonstrated. |
| 10 | Semantic routes and constrained structures | B06 integration passes; every approved cue selects the correct branch; ambiguous cues stop/wait; underpass/tunnel/bridge clearance and edge protection physically verified. |
| 11 | Dynamic obstacles and traffic management | B08 integration passes; all crossing tests stop before the approved boundary; stable wait and timed clear condition before resume; persistent blockage reaches bounded timeout. |
| 12 | Grasp/carry, precision parking and return | B07 integration passes; ten approved cycles with independently confirmed grasp/retention; verified payload footprint/stopping limits; parking/return tolerances frozen and met. |
| 13 | Finale qualification and offline endurance | Ten consecutive full missions with internet disconnected and no workstation dependency; no contact/unintended actuation; resource/thermal/storage budgets met; reproducible cold boot/deployment. |
| 14 (optional) | Reinforcement learning after core qualification | Explicit approval; compare to qualified baseline; adversarial/safety-envelope tests pass; policy cannot bypass safety; failure preserves the baseline release. |

Numbers are initial engineering proposals, not competition specifications or measured results. P05 is the first scheduled physical commissioning gate; preceding stages establish only their declared evidence classes.

## Track B — Computer Vision

All modules live in `perception_core/` and remain ROS independent. Current Windows libraries are inspection evidence only. Verify each dependency on the chosen interpreter; use a separate supported interpreter/virtual environment if Python 3.14 is unsuitable. Do not modify system packages. Keep Linux ROS and Windows environments and platform-specific locks separate.

| Phase | Work | Acceptance gate |
|---|---|---|
| B00 | Module boundaries and portable observation contracts | Documentation and reservations only; no algorithms, acquisition or model downloads. |
| B01 | Dependency compatibility, live Logitech USB input and recorded video | Approved isolated environment; live capture only after explicit connection approval; model/formats recorded; live/recorded inputs emit the same contract; end-of-file, disconnect and timestamps tested. |
| B02 | Calibration and preprocessing | Repeatable calibration with held-out reprojection threshold frozen in advance; calibration ID/resolution checked; transforms/masks preserve coordinate mapping; invalid calibration rejected. |
| B03 | Free-space/traversability observations | Held-out scenes include slopes, texture changes, shadows and missing ground; uncertainty/unknown masks evaluated; no unverified metric depth or bridge-edge safety claims. |
| B04 | Traffic sign/signal recognition — PoC priority | Agreed classes/data split and per-class recall/false-positive/latency limits frozen; all pass on held-out data; temporal expiry and UNKNOWN response tested. |
| B05 | Parking-zone detection — PoC priority | Agreed bay appearances including absent/partial markings; detection/pose validity and error limits met; unsupported geometry remains unknown; missed bay triggers safe failure. |
| B06 | QR, AprilTag and symbolic routing — Finale | Known/unknown/duplicate/conflicting cues tested under agreed conditions; metric tag pose only with known size/calibration; correct route semantics and expiry. |
| B07 | Object detection and localization — Finale | Agreed objects/occlusion/data split; 2D metrics and any metric pose error pass frozen limits; unobservable depth flagged; gripper confirmation is independent. |
| B08 | Dynamic obstacle observations — Finale | Identity continuity, motion uncertainty and latency assessed with recorded/live approved scenes; distinguish camera ego-motion; no claim that optical motion alone proves collision-free passage. |
| B09 | Incremental ROS adapters and Pi performance | Adapters preserve core output without algorithm rewrite; contract parity and source freshness tests; measured Pi CPU/memory/latency within phase budgets; no internet/model fetch. |

B09 is sliced by capability: PoC integrates B04/B05 (and B03 if used); Finale later integrates B06/B07/B08. PoC never waits for all Finale slices of B09. Start with deterministic classical methods where adequate; model selection, weights and licenses require later review/approval. No AI model is downloaded in Phase 00.

## Coordination and dependency gates

1. A00/B00: shared image/observation contract and calibration IDs; register interface changes as decisions.
2. A01/B01: independent Windows/Linux environments; exchange fixtures and metadata, never virtual environments.
3. A03/B02: aligned time, frames, calibration and invalid-data policy. Offline fixtures unblock algorithm work without hardware claims.
4. A09: require B04/B05 and relevant B09 slices. Vision only supplies observations; mission applies rules and safety retains stopping authority.
5. A10/A11/A12: add Finale slices only after PoC acceptance.

Track B may continue approved recorded-data work while Track A is blocked by Linux/hardware. No unresolved dependency is marked passed. Contract version changes require compatibility review in both tracks.

## Phase 00 acceptance checklist

- P00-C01: required root files/directories and 15 package reservations exist.
- P00-C02: architecture, contracts, safety and both tracks are consistent.
- P00-C03: all requirements map to defined tests/modules/phases; required hardware decisions remain OPEN.
- P00-C04: all YAML templates parse and remain disabled; unverified hardware fields remain null.
- P00-C05: local links, required records and validator syntax/checks pass.
- P00-C06: local Git repository initialized.
- P00-C07: initial commit created if existing Git identity is usable; otherwise report BLOCKED with no invented identity. This conditional blocker does not invalidate completed documentation.
- P00-C08: no prohibited installation, hardware access, actuation, firmware/model implementation or existing-file replacement.
- P00-C09: acceptance report supplied and execution stops before Phase 01.

## Recommended next approval scope

Phase 01 outcome: portable vision is verified on the available camera and Windows environment; the whole-phase Linux/ROS gate and Logitech-specific confirmation remain BLOCKED. MSMF timed out while DirectShow passed. Do not promote the full Phase 01 gate or proceed to Phase 02. Resolve these remaining checks next; installation stays deferred until the user changes that instruction.

Phase 01 should first resolve ADR-016/017: choose the Linux environment and validate dependency matrices. Approve OS/ROS installation separately with concrete target details. Then create minimal buildable interfaces/description/mock foundations and meaningful non-actuating tests. For Track B, approve isolated environment preparation and recorded-input foundations first; live webcam work needs explicit connection authorization. Do not bundle autonomous tasks, motor commissioning or Finale modules into Phase 01.
