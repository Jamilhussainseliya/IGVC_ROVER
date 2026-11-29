"""Preview/control state shared by GUI and headless verification."""
from .metrics import FPSMeter
from .recording import Recorder, RecordingState, save_frame


class VisionSession:
    def __init__(self, config):
        self.config = config
        self.fps = FPSMeter(config.debug.fps_window)
        self.recorder = Recorder(config.recordings, config.recording)
        self.paused = False
        self.show_help = config.debug.show_help
        self.latest = None
        self.displayed = None
        self.frame_count = 0
        self.captures = []
        self.recordings = []
        self.events = []
        self.last_error = None

    def accept(self, frame):
        self.latest = frame
        self.frame_count += 1
        self.fps.update(frame.receipt_monotonic_ns)
        if not self.paused or self.displayed is None:
            self.displayed = frame
        if self.recorder.state == RecordingState.RECORDING:
            try:
                self.recorder.write(frame)
            except (OSError, RuntimeError) as error:
                self.last_error = str(error)
                self.events.append({"event": "recording_error", "reason": str(error)})

    def handle_key(self, key):
        if isinstance(key, int):
            key = chr(key & 0xff)
        key = key.lower()
        if key == 'q':
            self.events.append({"event": "quit_requested"})
            return False
        if key == 'p':
            self.paused = not self.paused
            self.events.append({"event": "preview_pause", "paused": self.paused})
        elif key == 'h':
            self.show_help = not self.show_help
            self.events.append({"event": "help_visibility", "visible": self.show_help})
        elif key == 's' and self.displayed is not None:
            try:
                path = save_frame(self.displayed, self.config.captures)
                self.captures.append(str(path))
                self.events.append({"event": "capture_saved", "path": str(path)})
            except (OSError, RuntimeError) as error:
                self.last_error = str(error)
                self.events.append({"event": "capture_error", "reason": str(error)})
        elif key == 'r':
            if self.recorder.state == RecordingState.RECORDING:
                self.recorder.stop()
                self.events.append({"event": "recording_stopped"})
            elif self.latest is not None:
                try:
                    self.recorder.start(self.latest)
                    self.recordings.append(str(self.recorder.path))
                    self.events.append({"event": "recording_started", "path": str(self.recorder.path)})
                except (OSError, RuntimeError) as error:
                    self.last_error = str(error)
                    self.events.append({"event": "recording_error", "reason": str(error)})
        return True

    def close(self):
        self.recorder.close()
