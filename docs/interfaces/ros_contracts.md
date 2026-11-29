# ROS interfaces, frames and units — design v0.1

Names are relative to the robot namespace. These are proposed contracts, not generated ROS definitions. Units are SI. Body commands use x linear m/s and z angular rad/s in base_link; unsupported lateral/other-axis requests are rejected before the controller. Positive body yaw is counter-clockwise about +z. Wheel signs are normalized using verified joint axes so positive forward wheel motion yields forward body motion.

| Name | Type | Publisher -> consumer / validity |
|---|---|---|
| camera/image_raw | sensor_msgs/msg/Image | Camera adapter -> perception; acquisition time, optical frame, declared encoding (normally bgr8) |
| camera/camera_info | sensor_msgs/msg/CameraInfo | Camera/calibration adapter -> perception; matching resolution/calibration |
| scan | sensor_msgs/msg/LaserScan | Lidar -> localization/navigation/safety; metres/radians, validity per ray |
| imu/data_raw | sensor_msgs/msg/Imu | IMU -> estimator/safety; rad/s and m/s^2; unavailable orientation marked explicitly |
| imu/magnetic_field | sensor_msgs/msg/MagneticField | Optional IMU -> calibrated estimator; tesla, no assumed motor-field immunity |
| ultrasonic/<id>/range | sensor_msgs/msg/Range | Acquisition -> safety/navigation; metres, verified field of view/limits |
| joint_states | sensor_msgs/msg/JointState | Hardware/state broadcaster -> description/diagnostics; measured radians/rad/s |
| odom/wheel | nav_msgs/msg/Odometry | Drive controller -> estimator; calibrated geometry, covariance; no competing TF |
| odometry/filtered | nav_msgs/msg/Odometry | Estimator -> navigation/safety; continuous local pose/twist with covariance |
| map | nav_msgs/msg/OccupancyGrid | Online mapper or approved saved-map source -> navigation; unknown cells remain unknown |
| control/cmd_vel_nav | geometry_msgs/msg/TwistStamped | Nav2 adapter -> arbiter; original intent timestamp retained |
| control/cmd_vel_manual | geometry_msgs/msg/TwistStamped | Authorized manual adapter -> arbiter; source lock/deadman and age checked |
| control/cmd_vel_candidate | geometry_msgs/msg/TwistStamped | Arbiter/collision pipeline -> safety gate; bounded candidate age |
| control/intent_status | aegis_interfaces/msg/CommandIntent | Arbiter -> safety; source, session, sequence, original time, validity; prevents restamping revival |
| control/cmd_vel_safe | geometry_msgs/msg/TwistStamped | Sole safety-gate output -> drive controller; volatile, bounded expiry |
| safety/state | aegis_interfaces/msg/SafetyState | Supervisor -> mission/diagnostics; periodic fresh state, reason codes, emergency-stop validity |
| safety/permit | aegis_interfaces/msg/SafetyPermit | Supervisor -> hardware transport -> MCU; independent session/sequence/expiry |
| hardware/motor_status | aegis_interfaces/msg/MotorStatus | Hardware -> safety/diagnostics; boot ID, capabilities, actual feedback/faults |
| perception/detections | vision_msgs/msg/Detection2DArray | Vision ROS adapter -> mission; 2D observations, source time and class confidence |
| perception/route_cues | aegis_interfaces/msg/RouteCueArray | Vision adapter -> mission; family, ID, confidence, validity, optional calibrated pose |
| perception/traffic_state | aegis_interfaces/msg/TrafficState | Vision adapter -> mission; STOP/WAIT/PROCEED/UNKNOWN, applicability and expiry |
| perception/observations | aegis_interfaces/msg/PerceptionObservationArray | Vision adapter -> navigation/mission; traversability, parking, object/dynamic observations with uncertainty |
| mission/state | aegis_interfaces/msg/MissionState | Executive -> diagnostics/operator; mission ID, task, progress and failure |
| diagnostics | diagnostic_msgs/msg/DiagnosticArray | Components/aggregator -> operator; health never grants motion |

## Services and actions

- safety/set_armed: std_srvs/srv/SetBool. False disarms; true requests checked arming. Preconditions and local/operator enable policy apply. No readiness override.
- safety/reset_fault: std_srvs/srv/Trigger. Clears only eligible latched faults; never directly enables motion.
- navigate_to_pose: nav2_msgs/action/NavigateToPose. Valid goal frame/time, bounded cancellation/failure.
- mission/execute: aegis_interfaces/action/ExecuteMission. Goal: mission ID/version and validated route/task specification. Feedback: current task/progress/state. Result: success/failure/cancel reason; no unbounded retry.
- gripper/operate: aegis_interfaces/action/OperateGripper. Goal: OPEN/CLOSE/HOLD and optional normalized aperture [0,1]. Feedback/result distinguish command completion, measured-position validity, verification availability and grasp CONFIRMED/NOT_CONFIRMED/UNKNOWN. Unknown servo travel is not converted to fabricated metres or angles.

## Custom message field contracts

All observation/state messages include header, schema_version, source_id, run_id, backend, valid and reason_code. Measurement messages preserve acquisition time; receipt time and monotonic age are additional metadata, never replacements for source time.

- CommandIntent: session_id, sequence (uint64), source enum, original_stamp, valid_for (Duration), active. Supervisor validates original age independently of downstream velocity publication. Candidate/source correspondence and source-lock changes require integration tests.
- SafetyState: state enum, reason_codes, readiness flags, estop_state (ACTIVE/RELEASED/UNKNOWN), fault_latched, active_source and most recent accepted sequence.
- SafetyPermit: session_id, sequence, valid_for, allowed_mode and limits_revision. The bridge cannot create a new permit or renew one by replaying old state.
- MotorStatus: boot_id, protocol_version, capability flags, armed, estop_state, last accepted sequences and named wheel records (encoder count, position/velocity validity, measured velocity and faults). Current/temperature fields are optional only if sensors exist.
- RouteCueArray: cues with family, identifier, confidence, observed pixel geometry, pose_valid and optional pose/covariance, calibration_id and expiry.
- TrafficState: state enum, confidence, approach/route applicability, observation sequence and expiry. UNKNOWN is not PROCEED.
- PerceptionObservationArray: typed observations defined by the portable contract; a pose/distance must carry frame, unit and validity.
- MissionState: mission/task IDs, state enum, progress validity, failure code and recovery/cancellation status.

Versioned IDL, array bounds and enum wire values are frozen in Phase 01/02 before implementation. This document does not claim generated message availability.

## QoS and freshness

Sensors normally use sensor-data QoS, volatile durability and bounded queues. Commands use bounded keep-last queues, volatile durability and explicit age/sequence checking. Reliable delivery never makes an old command valid. Safety/status streams are periodic; subscribers require current evidence. /tf_static uses standard TF behavior; dynamic transforms use acquisition time. Runtime rates, deadlines, covariance and physical timeout budgets remain unresolved (ADR-019/025/027).

## Frame authority

map -> odom -> base_link -> lidar_link / imu_link / camera_link -> camera_optical_frame, plus ultrasonic_<id>_link, verified suspension/wheel/gripper joints. Local fusion publishes odom -> base_link. Exactly one mapping/localization node publishes map -> odom. Robot description/state publishing owns sensor/joint transforms. No duplicate wheel-odometry base TF. No predefined map is required.

Meters, seconds, radians, m/s, rad/s, m/s^2 and tesla are explicit. REP 103 body axes: x forward/y left/z up; camera optical x right/y down/z forward. Roll/pitch remain available on slopes. Unobserved passive suspension states are not represented as measured facts.
