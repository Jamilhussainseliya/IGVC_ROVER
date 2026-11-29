# Host/MCU protocol proposal — design v0.1

This is a proposed AegisDrive firmware protocol. It is not an existing Cytron factory serial command set. No firmware is implemented. Transport (USB serial/UART), framing, wire enum values, channel allocation and physical deadlines remain OPEN in ADR-003/006/019/023.

## Interface

The ros2_control hardware plugin exposes six named velocity command interfaces and measured position/velocity state interfaces. Candidate names: front_left_wheel_joint, middle_left_wheel_joint, rear_left_wheel_joint, front_right_wheel_joint, middle_right_wheel_joint, rear_right_wheel_joint. Final URDF joint axes and signs require steering/geometry verification. Channel pairing is not assumed.

HAL lifecycle: configure (validate capabilities/mapping), activate (requires verified readiness; does not itself grant motion), read (bounded feedback), write (fresh targets/permit only), stop, deactivate. No generic ROS raw-PWM topic bypasses safety.

## Proposed wire messages

Every frame contains protocol version, message type, bounded payload length, session ID, sequence and checksum. Select a tested framing/CRC scheme before implementation; COBS plus CRC32 is a candidate, not an installed capability.

| Message | Semantic fields |
|---|---|
| HELLO / CAPABILITIES | Protocol/firmware version, boot ID, wheel/channel capabilities, feedback/estop/hold support |
| CONFIGURE | Explicit named-wheel mapping, calibrated conversion/limits revision; invalid/missing values rejected |
| ARM / DISARM / RESET | Transaction ID, request/session and checked state; ACK/NACK never implies physical user authorization |
| SET_WHEEL_TARGETS | Exactly the configured six named targets in rad/s, original intent identity, sequence and bounded lifetime |
| SAFETY_PERMIT | Independent supervisor session/sequence/lifetime and limits revision; no bridge-generated renewal |
| FEEDBACK | Boot ID, encoder counts, measured velocities/validity, last accepted sequences, state and supported faults |
| GRIPPER_REQUEST / STATUS | Calibrated operation, bounded lifetime, supported feedback and UNKNOWN grasp where unobserved |
| STOP / FAULT | Stop category, reason, resulting inhibit state and fault latch |

Frame sizes, integer widths, byte order, checksum parameters and resynchronization are required Phase 02 specification work. No unverified electrical interface or pin number is encoded here.

## Required behavior

Use MCU-local monotonic elapsed time. Independently expire command and permit; receiving heartbeats alone cannot keep a drive target alive. Reject bad length/checksum/version/session, duplicate/reordered/expired frames, non-finite targets, invalid mappings and out-of-limit requests. Use bounded queues and explicit ACK/NACK. A new boot ID invalidates the session and requires disarmed negotiation. Reconnect and emergency-stop release never rearm.

The MCU must enforce output limits even if the host fails. Stop/hold behavior is contingent on verified brake/coast/incline mechanics; zero output is not assumed safe on slopes. Driver faults and unavailable feedback inhibit affected operation according to the reviewed hazard response.

Tests T02-001/T02-002 use fake clocks/transports first. T05-001/T05-002 establish actual topology, encoder conversion, watchdog behavior and independent emergency-stop outcomes with explicit physical approval. No PHYSICAL result exists in Phase 00.
