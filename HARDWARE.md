# Provisional hardware and verification

Phase 01 update: source 0 opened via DirectShow at actual 640x480, about 30 FPS; OS inventory reports Integrated Webcam and no Logitech identity was found. This establishes available-camera operation, not Logitech or other robot verification. MSMF timed out. No robot controller, actuator or other sensor was accessed. See [Phase 01 report](docs/verification/phase01_report.md). Electrical/mechanical decisions remain OPEN.

**Physical verification: NOT RUN.** No hardware connection, webcam opening, encoder reading, servo motion or motor activation is performed in Phase 00. Manufacturer documentation is reference evidence only. Models, revisions, wiring, ratings, geometry and calibration remain provisional.

| Item | Provisional role | Decision and required evidence |
|---|---|---|
| Raspberry Pi 5 | Onboard compute | ADR-016/026: actual memory, storage, power, cooling, image and sustained performance |
| Logitech USB webcam | RGB acquisition | ADR-008: model, USB identity, formats/resolutions/rates, exposure/latency and calibration |
| RPLIDAR C1 | Planar obstacle/mapping observations | ADR-009: pinned driver, Jazzy/arm64 build, adapter, firmware, mounting/timing |
| Six geared DC motors | Locomotion | ADR-003/004/005: topology, independent/paired control, rated/stall currents and limits |
| Six quadrature encoders | Wheel feedback | ADR-006: electrical interface, counts per wheel revolution, rate/polarity and capture resources |
| Cytron MOTION 2350 Pro | Candidate MCU/drives | ADR-003/023: revision, four-channel limitation, added drivers/controllers and resource allocation |
| Steering mechanism | Kinematic model | ADR-007: skid steering versus steerable wheels and actuator requirements |
| MPU9250 | Inertial sensing | ADR-010: breakout/interface, axes, mounting, calibration and magnetic interference |
| Ultrasonic sensors | Supplementary proximity | ADR-027: model/count/interface, placement, validity, crosstalk and timeout |
| Servo gripper | Object handling | ADR-014: mechanism/travel, position sensing, grasp/retention and power-loss behavior |
| Independent emergency stop | Electrical hazard inhibition | ADR-011: circuit, actuator coverage, valid feedback, reset/rearm and faults |
| Incline holding | Safe stopping on slopes | ADR-012: brake/coast/hold, rollback prevention and payload conditions |
| Downward ToF or equivalent | Candidate edge sensing | ADR-013: coverage, surface effects and physically tested bridge-edge protection |
| Chassis, suspension, payload | Collision/stability model | ADR-015: geometry, mass, joints, swept footprint, clearance and loaded center of mass |

[Cytron documentation](https://www.cytron.io/p-motion-2350-pro) lists four motor channels and board revisions. One board does not establish six independent drives. No motor pairing or parallel wiring is approved here. See the [decision register](docs/decisions/register.yaml).

Before physical integration, record exact device/revision IDs, manufacturer references, reviewed wiring/connectors, electrical compatibility, supply/protection design, encoder decoding and capture capacity. Measure geometry/direction conventions, extrinsics and calibration uncertainty. Verify emergency-stop coverage before powered commands.

No pin assignment, rating, serial parameter, servo pulse limit or physical speed/tilt/watchdog value is finalized. Hardware configuration contains nulls and `verified: false` deliberately.

A later approval must authorize hardware connection and powered test scope. Use a reviewed secured commissioning procedure with bounded commands, independent stop and evidence capture. Existing approval remains valid within its unchanged scope. Record physical outcomes separately from mocks and simulation.

Power removal, ramp holding and payload retention are distinct questions. Listed sensors do not establish drop-off or overhead-clearance coverage. Unresolved hazards block the affected physical task.
