# Configuration contract, schema version 1

The five Phase 00 YAML files are documentation templates, not operational robot configurations. No robot runtime loader is implemented. Phase 01 adds separate [vision.yaml](../../config/vision.yaml) with a strict camera-only loader; it defaults to mock and rejects motor enabling. See [vision usage](../../perception_core/README.md). Future robot loaders must validate before device access; unknown/invalid values fail closed.

common.yaml has exactly schema_version, kind, project, phase, operational, launchable, connect_devices, actuation_allowed, network_required and safety. Phase is the string 00. All operation/device/actuation flags are false. Network dependency is false. Safety requires supervisor, MCU watchdog, independent emergency stop, explicit arm and original intent expiry; automatic_fault_rearm is false; default_estop_state is UNKNOWN. Command/permit timeouts, speed limits and maximum tilt remain null pending ADR-019.

Each profile has schema_version, kind, extends, backend, settings_status, the four disabled flags and use_sim_time. extends is ../common.yaml. Backends are mock, sim, replay and hardware. Mock/sim/replay use simulated/replay clock domains; hardware does not. Replay additionally declares actuator_backend: disconnected. Hardware additionally contains hardware with verified: false, declared_motor_count: 6 (provisional user inventory), and null controller, motor, geometry, sensor, stop/hold, gripper and pin fields.

No pin assignment, electrical rating, calibrated measurement or safe physical timeout is finalized. No inherited value makes a template launchable. Runtime schema evolution and actual default-merging logic require a later approved implementation and tests.

Phase 00 validation rejects duplicate keys, unexpected/missing fields, enabled operation flags, disabled safety requirements, non-null unverified hardware fields, invalid extends paths and replay actuator coupling. It includes in-memory negative probes. This is a project-specific structural audit, not a generic JSON Schema validator or physical safety certification.
