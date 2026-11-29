# Engineering tools

Phase 01: verify_vision_artifacts.py decodes only existing local image/video files referenced by run reports, compares dimensions and timestamp-sidecar counts, and records checksums. Current automated regression is `.venv-win/Scripts/python.exe -B -m pytest -q`. The Phase 00 validator below is historical and intentionally rejects implemented runtime files.

validate_phase00.py audits documentation, traceability, reserved package/module folders and disabled YAML. It uses existing Python/PyYAML, performs no installation or hardware operation, and writes only when a new --report path is supplied. No ROS runtime or physical safety claim follows from its success.
