# Sensor contracts — design v0.1

No devices are opened by Phase 00. Rates, electrical interfaces, serial settings, extrinsics and covariances are unverified.

All adapters provide bounded start/read/stop/status behavior, source acquisition time, receipt time, sequence, backend, device identity, frame, validity/reason and calibration revision. Missing/stale/invalid data is explicit; do not reuse a last value indefinitely. Capture failures report diagnostics and trigger the consumer's required-input policy.

| Sensor | Physical adapter candidate | Validity and required verification |
|---|---|---|
| Logitech USB webcam | Linux V4L2-compatible ROS driver; Windows capture adapter for Track B | Exact model and supported backend/formats; encoding/resolution, timestamps, exposure/latency, calibration ID; one acquisition owner per device |
| RPLIDAR C1 | Pinned SLAMTEC sllidar_ros2 driver | Actual Jazzy/arm64 build; adapter/firmware/serial parameters; scan direction, missing rays, range validity, time and mount |
| MPU9250 | Verified I2C/SPI acquisition on suitable processor | Breakout electrical compatibility; axes, bias, scale, orientation availability and covariance; magnetometer fusion only after interference testing |
| Quadrature encoders | MCU capture, resource allocation unresolved | Exact channels, polarity, decoding multiplier, gearbox ratio and counts per wheel revolution; maximum count rate, rollover and reboot ID |
| Ultrasonic sensors | Verified acquisition processor/interface | Model/count, safe electrical interface, trigger scheduling/crosstalk, timeout, range/FOV and mounting |
| Emergency-stop feedback | Monitored circuit input if supported | ACTIVE/RELEASED/UNKNOWN; missing feedback cannot be treated as released; feedback does not replace independent electrical action |
| Gripper feedback | Position/contact/load sensing if verified | Commanded aperture differs from measured aperture and confirmed grasp; unsupported feedback remains UNKNOWN |

Raw IMU acceleration convention and gravity handling must match the estimator; do not subtract gravity twice. Use orientation_covariance[0] = -1 when standard Imu orientation is unavailable. Encoders retain integer raw counts and boot/session identity; convert using verified wheel-output resolution. Report capability flags for unsupported current/temperature readings.

Mock/simulation/replay adapters emit the same semantic contract and distinct backend provenance. Invalid synthetic inputs, dropped frames and sensor disconnects are required fixtures. Recorded timestamps and calibration remain attributable to the original acquisition.
