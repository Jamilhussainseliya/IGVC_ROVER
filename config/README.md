# Documentation-only YAML

Phase 01 adds [vision.yaml](vision.yaml), a separate validated camera-only configuration. It defaults to mock and rejects enabled motor output. It does not inherit from or enable the robot templates below.

[common.yaml](common.yaml) and [profiles](profiles/) reserve configuration structure. Every profile is disabled: operational, launchable, connect_devices and actuation_allowed are false. Physical thresholds and hardware measurements are null. These templates cannot establish hardware readiness. [Contract](../docs/interfaces/configuration.md).

The Phase 00 validator reads defaults/profile relationships for structural auditing only; no runtime loader/launch implementation exists. Mock/sim/replay do not authorize physical devices. Replay explicitly disconnects its actuator backend.
