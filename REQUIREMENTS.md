# Requirements

Source: the user's RoboFest Gujarat 6.0 IGVC specification and Phase 00 approval, 2026-11-26 (Asia/Calcutta). Official organizer rulebook revision and course dimensions are unverified; see [competition assumptions](docs/competition/README.md).

IDs below are authoritative. The [traceability matrix](docs/verification/requirements_to_tests.csv) maps every requirement to phases, modules and [test definitions](docs/verification/test_catalog.yaml). A mapping is a verification plan, not a result. Dated reports contain actual evidence.

## PoC — highest mission priority

| ID | Requirement |
|---|---|
| POC-001 | Navigate straight autonomously and stop accurately at an explicitly defined goal. |
| POC-002 | Traverse approved ramps and uneven terrain, including safe stopping/holding. |
| POC-003 | Detect/avoid static obstacles and recover the intended route without contact. |
| POC-004 | Recognize the agreed traffic signs/signals and perform the correct response. |
| POC-005 | Park autonomously within agreed pose and clearance limits. |

## Grand Finale — architecture supported, implementation deferred

| ID | Requirement |
|---|---|
| FIN-001 | Navigate routes containing left and right turns. |
| FIN-002 | Avoid static obstacles during the integrated mission. |
| FIN-003 | Traverse ramps, uneven surfaces, underpasses, tunnels and narrow bridges within verified sensing/geometry limits. |
| FIN-004 | Grasp and carry the specified object with independently verified grasp/retention. |
| FIN-005 | Select routes from QR, AprilTag or symbolic cues; handle unknown/conflicting cues safely. |
| FIN-006 | Detect dynamic obstacles, stop, wait and resume only when clear conditions hold. |
| FIN-007 | Apply explicit traffic-management rules and bounded waiting. |
| FIN-008 | Complete precision parking and a return mission. |
| OPT-001 | Optionally evaluate reinforcement learning after core qualification; preserve safety authority. |

## Engineering

| ID | Requirement |
|---|---|
| ENG-001 | Use Ubuntu 24.04/Jazzy/Harmonic subject to package/device verification. |
| ENG-002 | Provide modular ROS packages and ROS-independent vision core with documented ownership. |
| ENG-003 | Provide HAL and explicit mock, simulation, replay and hardware boundaries. |
| ENG-004 | Support Logitech USB webcam and recorded video without requiring a Raspberry Pi camera. |
| ENG-005 | Provide calibration, preprocessing and uncertainty-aware free-space/traversability observations. |
| ENG-006 | Integrate lidar, IMU, encoders and ultrasonics with timed, valid sensor interfaces. |
| ENG-007 | Use verified motor topology, encoder feedback, control protocol and closed-loop wheel control. |
| ENG-008 | Provide an independent safety supervisor and single final motion-command gate. |
| ENG-009 | Provide MCU command/permit watchdogs, drive timeout and no unintended rearming. |
| ENG-010 | Preserve emergency-stop action independent of ROS, Linux and communication. |
| ENG-011 | Validate YAML configuration; unknown physical values cannot authorize operation. |
| ENG-012 | Provide meaningful unit, integration, replay, simulation and physical acceptance tests. |
| ENG-013 | Provide structured logging, diagnostics and explicit evidence provenance. |
| ENG-014 | Use local Git version control and configured identity only. |
| ENG-015 | Execute missions onboard without internet or a remote workstation. |
| ENG-016 | Define SI units, frames, timestamps, freshness and transform ownership. |
| ENG-017 | Navigate without assuming continuous lines, predefined maps or known obstacles. |
| ENG-018 | Isolate Windows/Linux Python environments; verify dependency/interpreter support, including Python 3.14 uncertainty. |
| ENG-019 | Provide bounded cancellation, failure handling and visible mission state. |
| ENG-020 | Provide object localization with explicit scale/pose validity; never invent monocular depth. |
| ENG-021 | Adjust safety/navigation envelopes for verified footprint, suspension, slope and payload. |

## Process and Phase 00

| ID | Requirement |
|---|---|
| PROC-001 | Inspect the environment read-only and record errors and limitations. |
| PROC-002 | Create approved documentation and a non-operational modular scaffold. |
| PROC-003 | Maintain engineering decisions and complete requirements-to-test traceability. |
| PROC-004 | Coordinate Track A and Track B with dependencies and explicit gates. |
| PROC-005 | Never fabricate hardware results, specifications, pinouts or electrical ratings. |
| PROC-006 | Require explicit approval for hardware connections and physical motor actuation; Phase 00 permits neither. |
| PROC-007 | Preserve existing files; do not overwrite/delete without approval. |
| PROC-008 | Verify each approved phase and stop at its authorized boundary; Phase 01 forbids automatic Phase 02 progression. |

## Measurement policy

All numeric mission targets in PLANS.md are proposals. Freeze course-specific thresholds and procedures before the relevant phase. Physical limits require actual geometry, payload, stopping and sensor measurements. Confidence scores, simulation traversals and driver READMEs do not establish physical capability.

A mission still needs a destination/route objective when no predefined map exists. Online local maps, relative goals and topological cues are candidates. Unknown space stays unknown. GPS, continuous lanes, known sign sizes and depth sensing are not assumed.
