# Portable vision contract — design v0.1

Phase 01 implementation of the acquisition subset is described in [vision usage](../../perception_core/README.md). ImageFrame records host receipt with explicit domain and unknown exposure time. Calibration/observation algorithms and ROS adapters remain deferred. The original Phase 00 design below is historical.

No algorithm, acquisition module or model is implemented in Phase 00. The Windows and Linux environments stay isolated. Verify supported interpreter and dependencies (ADR-017) before installation; existing Python 3.14 packages are not blanket compatibility evidence.

## Direction of dependency

ROS adapter -> portable vision core -> explicit image/data inputs. The core never imports rclpy, ROS message types or ROS clocks. No device opening, model download or UI at import. Windows webcam, recorded video, Linux V4L2 and ROS subscriptions are interchangeable acquisition adapters. Later implementations may use arrays/OpenCV internally but public semantics remain stable and versioned.

## Input and output records

ImageFrame: schema_version, source_id, frame_id, sequence, acquisition_timestamp, timestamp_domain, receipt_monotonic_time, backend, image, encoding, width/height, calibration_id and validity/reason. Distinguish media presentation time, host time and sensor exposure time; do not label receipt time as known exposure time. Recorded source metadata and EOF are explicit.

CameraCalibration: ID/revision, source/device identity, image size, distortion model, intrinsic/distortion parameters, optional extrinsics with frame/unit, calibration method, evaluation metrics and validity. Cropping/resizing/preprocessing returns a coordinate mapping so detections refer to the correct image/calibration.

Observation: schema_version, source/frame/sequence, original acquisition time/domain, calibration/algorithm/model ID, backend, kind, label/identifier, confidence meaning, geometry, units, validity/reason and uncertainty. Image boxes/polygons use documented pixel coordinates relative to original image; normalized coordinates must be explicitly identified. Metric distance/pose is optional and invalid when unobservable. Include expiry and source image identity.

## Reserved outputs

| Module | Output and conservative interpretation |
|---|---|
| acquisition | Live/recorded ImageFrame, timestamp quality, discontinuity, disconnect and EOF |
| calibration | CameraCalibration and held-out error evidence; no invented intrinsics |
| preprocessing | Processed image/masks plus original-coordinate mapping |
| traversability | Free/occupied/unknown masks or calibrated ground-plane hypotheses, uncertainty and validity; not a certified edge detector |
| traffic | Sign/signal class and STOP/WAIT/PROCEED/UNKNOWN observation, confidence and applicability |
| fiducials | QR/AprilTag/symbol ID; pose only when geometry/size/calibration justify it; unknown/conflicting IDs explicit |
| objects | 2D detections; optional calibrated 3D estimate with uncertainty; no arbitrary monocular depth |
| parking | Candidate zone/geometry/pose validity; supports partial/absent markings and UNKNOWN |
| dynamic_obstacles | Tracked observations/motion uncertainty with camera ego-motion handling; collision decisions remain downstream |

## ROS adaptation

aegis_perception converts these records to standard detections and custom observation/route/traffic messages. It preserves source time, frame, calibration ID, uncertainty and invalidity. Integration tests compare direct core output against adapted output on the same fixture. The adapter cannot reinterpret UNKNOWN as safe. Both core and adapter execute offline; optional model assets need approved local manifests/checksums.

PoC requires B04/B05 and their incremental B09 adapters. Finale B06/B07/B08 must not delay PoC. Benchmark on the Pi before selecting frame rates/models; Windows throughput does not establish onboard performance. Gripper command completion and actual grasp are separate from visual object detection.
