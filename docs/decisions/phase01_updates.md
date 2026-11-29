# Phase 01 decision evidence updates — 2026-11-26

The original register remains authoritative and unchanged. No hardware/electrical decision is closed.

| Decision | New evidence | Remaining decision |
|---|---|---|
| ADR-008 | OS lists Integrated Webcam; OpenCV source 0 delivers 640x480/~30 FPS via DirectShow. Index/name mapping and Logitech model unverified. | Connect/identify the actual Logitech, enumerate its formats and test its negotiated settings. |
| ADR-016 | WSL 3.0.5; one Ubuntu 26.04.1 WSL2 distro, Python 3.14.4; /opt/ros absent. | User deferred separate Ubuntu 24.04 installation. Preserve existing distro. |
| ADR-017 | Isolated Windows Python 3.14.7 wheels/imports/pip-check and 49 tests passed. | Windows 3.12 and target Linux/Jazzy compatibility remain NOT RUN. |
| ADR-019 | Camera-only open/read/reconnect budgets are configured and tested. | These are not motor/safety-permit/physical stopping budgets; robot limits remain null. |
| ADR-020 | Only acquisition/debug/recording implemented; no models or downstream algorithms. | Later data/method/model selection requires approved scope. |

MSMF timed out on this camera both before and after its process-local hardware-transform option. DirectShow is the Windows auto default. This is a recorded device/backend limitation, not a change to the approved robotics architecture. See [report](../verification/phase01_report.md).
