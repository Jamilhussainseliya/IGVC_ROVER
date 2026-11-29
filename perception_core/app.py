"""AegisDrive camera-only debug application and bounded evidence runs."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import re
import time

import cv2

from .acquisition import make_source
from .acquisition.discovery import enumerate_cameras
from .config import ConfigurationError, load_config
from .contracts import Status
from .debug import open_window, render
from .session import VisionSession


def run(config, *, headless=False, max_frames=None, duration=None, record=False,
        save_first=False, unpaced=False, source_factory=make_source):
    source = source_factory(config)
    session = VisionSession(config)
    started = time.monotonic()
    last_status = Status.CLOSED
    failures = []
    actual_resolution = None
    latencies = []
    first_receipt = last_receipt = None
    exit_reason = "QUIT"
    window_created = False
    window_id = None
    last_event = None
    try:
        if not headless:
            window_id = open_window(config.debug.title)
            window_created = True
            cv2.resizeWindow(window_id, min(config.input.width + 400, 1600), min(max(config.input.height, 420), 900))
        while True:
            cycle = time.monotonic()
            if duration is not None and cycle - started >= duration:
                exit_reason = "DURATION_LIMIT"
                break
            result = source.read()
            if (result.status, result.reason) != last_event:
                session.events.append({"event": "source_status", "status": result.status.value,
                                       "reason": result.reason, "elapsed_s": cycle-started})
                last_event = (result.status, result.reason)
            last_status = result.status
            if result.frame is not None:
                frame = result.frame
                if first_receipt is None:
                    first_receipt = frame.receipt_monotonic_ns
                last_receipt = frame.receipt_monotonic_ns
                actual_resolution = [frame.image.shape[1], frame.image.shape[0]]
                latencies.append(frame.read_duration_ms)
                # Start before accept so the first requested frame is encoded too.
                if record:
                    session.latest = frame
                    session.handle_key('r')
                    record = False
                session.accept(frame)
                if save_first:
                    session.handle_key('s')
                    save_first = False
            if result.status in {Status.EOF, Status.EXHAUSTED, Status.CLOSED}:
                exit_reason = result.status.value
                if result.status == Status.EXHAUSTED:
                    failures.append(result.reason)
                break
            if not headless:
                cv2.imshow(window_id, render(session, result.status, config.input.camera_source if config.input.mode == 'camera' else config.input.mode))
                if not session.handle_key(cv2.waitKey(1)):
                    break
                if cv2.getWindowProperty(window_id, cv2.WND_PROP_VISIBLE) < 1:
                    break
            if max_frames is not None and session.frame_count >= max_frames:
                exit_reason = "FRAME_LIMIT"
                break
            if result.frame is None:
                time.sleep(0.02)
            elif not unpaced and config.input.mode != 'camera':
                rate = source.metadata.get('reported_fps') or config.input.fps
                time.sleep(max(0.0, 1.0/rate - (time.monotonic()-cycle)))
    except (OSError, RuntimeError, cv2.error) as error:
        failures.append(f"{type(error).__name__}: {error}")
        exit_reason = "ERROR"
    finally:
        # A writer failure must not prevent camera/process cleanup.
        try:
            session.close()
        finally:
            try:
                source.close()
            finally:
                if window_created:
                    cv2.destroyAllWindows()
    if session.last_error:
        failures.append(session.last_error)
    if not session.frame_count:
        failures.append('No valid input frames received')
    elif exit_reason == 'DURATION_LIMIT' and last_status in {Status.INVALID, Status.RECONNECTING}:
        failures.append('Input was unavailable at the end of the bounded run')
    elapsed_receipts = ((last_receipt-first_receipt)/1e9
                        if first_receipt is not None and last_receipt is not None else 0)
    measured = (session.frame_count-1)/elapsed_receipts if elapsed_receipts > 0 else 0.0
    return {"schema_version": 1, "mode": config.input.mode,
            "evidence_class": {"mock": "MOCK", "video": "REPLAY", "camera": "PHYSICAL"}[config.input.mode],
            "motor_output": "DISABLED", "requested_resolution": [config.input.width, config.input.height],
            "requested_fps": config.input.fps, "actual_resolution": actual_resolution,
            "measured_delivery_fps": measured, "frames": session.frame_count,
            "mean_host_read_ms": sum(latencies)/len(latencies) if latencies else None,
            "exposure_to_receipt_latency_ms": None, "timestamp_note": "Host receipt is not sensor exposure time; video also carries media PTS.",
            "source_metadata": source.metadata, "exit_reason": exit_reason,
            "preview_requested": not headless, "preview_window_created": window_created,
            "window_title": config.debug.title if window_created else None,
            "resources_released": source.closed, "recordings": session.recordings,
            "captures": session.captures, "last_recording_frames": session.recorder.frames_written,
            "events": session.events, "errors": failures,
            "status": "PASS" if session.frame_count > 0 and not failures else "FAIL"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('config/vision.yaml'))
    parser.add_argument('--mode', choices=['mock', 'video', 'camera'])
    parser.add_argument('--source', help='Camera index or Linux /dev/videoN')
    parser.add_argument('--video', type=Path)
    parser.add_argument('--backend', choices=['auto', 'dshow', 'msmf', 'v4l2'])
    parser.add_argument('--headless', action='store_true')
    parser.add_argument('--max-frames', type=int)
    parser.add_argument('--duration', type=float)
    parser.add_argument('--record', action='store_true')
    parser.add_argument('--save-frame', action='store_true')
    parser.add_argument('--unpaced', action='store_true')
    parser.add_argument('--list-cameras', action='store_true')
    parser.add_argument('--max-devices', type=int, default=4)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[1]
    if args.max_frames is not None and args.max_frames < 1:
        parser.error('--max-frames must be positive')
    if args.duration is not None and not 0 < args.duration <= 86400:
        parser.error('--duration must be finite and positive (<=86400 seconds)')
    if args.report:
        args.report = args.report.resolve()
        if not args.report.is_relative_to(root) or args.report.exists():
            parser.error('--report must be a new path in the workspace')
    try:
        config = load_config(args.config, root)
        changes = {}
        if args.mode:
            changes['mode'] = args.mode
        if args.source is not None:
            if not ((args.source.isdigit() and 0 <= int(args.source) <= 255) or re.fullmatch(r'/dev/video\d+', args.source)):
                raise ConfigurationError('Camera source must be an index or /dev/videoN')
            changes['camera_source'] = int(args.source) if args.source.isdigit() else args.source
        if args.backend:
            changes['backend'] = args.backend
        if args.video:
            video = args.video.resolve()
            if not video.is_file():
                raise ConfigurationError('Recorded input does not exist')
            changes['video_path'] = video
        config = replace(config, input=replace(config.input, **changes))
        if config.input.mode == 'video' and config.input.video_path is None:
            raise ConfigurationError('Video input requires --video or video_path')
        if args.list_cameras:
            result = enumerate_cameras(config, args.max_devices)
        else:
            result = run(config, headless=args.headless, max_frames=args.max_frames,
                         duration=args.duration, record=args.record,
                         save_first=args.save_frame, unpaced=args.unpaced)
    except (ConfigurationError, ValueError, OSError) as error:
        parser.error(str(error))
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        with args.report.open('x', encoding='utf-8') as handle:
            json.dump(result, handle, indent=2, allow_nan=False)
            handle.write('\n')
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result.get('status', 'PASS') == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
