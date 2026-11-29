"""Unique local artifacts, CFR video plus per-frame timing/provenance sidecars."""
from datetime import datetime, timezone
from enum import Enum
import json
from pathlib import Path
from uuid import uuid4

import cv2


class RecordingError(RuntimeError):
    pass


class RecordingState(str, Enum):
    IDLE = "IDLE"
    RECORDING = "RECORDING"
    ERROR = "ERROR"


def _name(prefix):
    return f"{prefix}_{datetime.now(timezone.utc):%Y%m%dT%H%M%S_%fZ}_{uuid4().hex[:8]}"


def save_frame(frame, directory: Path):
    directory.mkdir(parents=True, exist_ok=True)
    stem = directory / _name(frame.source_id.split(':')[0])
    path = stem.with_suffix('.png')
    ok, encoded = cv2.imencode('.png', frame.image)
    if not ok:
        raise RecordingError("PNG encoding failed")
    with path.open('xb') as handle:
        handle.write(encoded.tobytes())
    with stem.with_suffix('.json').open('x', encoding='utf-8') as handle:
        json.dump(frame.metadata(), handle, indent=2)
        handle.write('\n')
    return path


class Recorder:
    def __init__(self, directory, config, writer_factory=cv2.VideoWriter):
        self.directory, self.config, self._factory = Path(directory), config, writer_factory
        self.state = RecordingState.IDLE
        self._writer = None
        self._sidecar = None
        self._size = None
        self.path = None
        self.frames_written = 0
        self.last_error = None

    def start(self, frame):
        if self.state == RecordingState.RECORDING:
            raise RecordingError("Recording already active")
        self.directory.mkdir(parents=True, exist_ok=True)
        stem = self.directory / _name(frame.source_id.split(':')[0])
        self.path = stem.with_suffix(self.config.extension)
        self.frames_written = 0
        self.last_error = None
        self._size = (frame.image.shape[1], frame.image.shape[0])
        try:
            # Reserve this exact new path; never replace an existing recording.
            with self.path.open('xb'):
                pass
            self._writer = self._factory(str(self.path), cv2.VideoWriter_fourcc(*self.config.codec), self.config.fps, self._size)
            if not self._writer.isOpened():
                raise RecordingError("VideoWriter failed to open codec/container")
            self._sidecar = stem.with_suffix('.frames.jsonl').open('x', encoding='utf-8')
            self.state = RecordingState.RECORDING
        except Exception as error:
            self._fail(str(error))
            raise RecordingError(str(error)) from error

    def _release(self):
        writer, sidecar = self._writer, self._sidecar
        self._writer = self._sidecar = None
        try:
            if writer is not None:
                writer.release()
        finally:
            if sidecar is not None:
                sidecar.close()

    def _fail(self, error):
        self.last_error = error
        self.state = RecordingState.ERROR
        self._release()

    def write(self, frame):
        if self.state != RecordingState.RECORDING:
            raise RecordingError("Recording is not active")
        try:
            if (frame.image.shape[1], frame.image.shape[0]) != self._size:
                raise RecordingError("Frame size changed; recording stopped without resizing data")
            self._writer.write(frame.image)
            metadata = frame.metadata()
            metadata.update(recording_index=self.frames_written, nominal_encoding_fps=self.config.fps)
            self._sidecar.write(json.dumps(metadata) + '\n')
            self._sidecar.flush()
            self.frames_written += 1
        except Exception as error:
            self._fail(str(error))
            raise RecordingError(str(error)) from error

    def stop(self):
        self._release()
        if self.state != RecordingState.ERROR:
            self.state = RecordingState.IDLE

    close = stop
