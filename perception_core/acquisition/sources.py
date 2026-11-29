"""Input lifecycle and conservative frame validity; no ROS dependency."""
import time

import cv2
import numpy as np

from ..contracts import ImageFrame, ReadResult, Status, valid_image
from .device import CameraDevice, _finite_positive


class MockSource:
    def __init__(self, config, monotonic_ns=time.monotonic_ns):
        self.config = config
        self._clock = monotonic_ns
        self.sequence = 0
        self.closed = False
        self.metadata = {"backend": "MOCK", "device_model": None,
                         "reported_width": config.width, "reported_height": config.height,
                         "reported_fps": config.fps, "evidence_class": "MOCK"}

    def read(self):
        if self.closed:
            return ReadResult(Status.CLOSED)
        if self.sequence >= self.config.mock_frames:
            return ReadResult(Status.EOF)
        start = self._clock()
        number = self.sequence
        x = np.arange(self.config.width, dtype=np.uint16)[None, :]
        y = np.arange(self.config.height, dtype=np.uint16)[:, None]
        image = np.empty((self.config.height, self.config.width, 3), dtype=np.uint8)
        image[:, :, 0] = (x + (number * 3) % 256) % 256
        image[:, :, 1] = (y + (number * 5) % 256) % 256
        image[:, :, 2] = (x // 2 + y // 2 + (number * 7) % 256) % 256
        end = self._clock()
        self.sequence += 1
        frame = ImageFrame(image, self.sequence, "mock:deterministic", "MOCK",
                           round(number / self.config.fps * 1e9), "SYNTHETIC",
                           end, (end - start) / 1e6, number / self.config.fps)
        return ReadResult(Status.CONNECTED, frame)

    def close(self):
        self.closed = True


class VideoSource:
    def __init__(self, config, capture_factory=cv2.VideoCapture,
                 monotonic_ns=time.monotonic_ns, wall_ns=time.time_ns):
        self.config = config
        self._factory = capture_factory
        self._clock, self._wall = monotonic_ns, wall_ns
        self._capture = None
        self.sequence = 0
        self.closed = False
        self.finished = False
        self.metadata = {"backend": "VIDEO", "evidence_class": "REPLAY"}

    def read(self):
        if self.closed:
            return ReadResult(Status.CLOSED)
        if self.finished:
            return ReadResult(Status.EOF)
        if self._capture is None:
            self._capture = self._factory(str(self.config.video_path))
            if not self._capture.isOpened():
                self.close()
                return ReadResult(Status.EXHAUSTED, reason="Video could not be opened")
            self.metadata.update(reported_width=_finite_positive(self._capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                                 reported_height=_finite_positive(self._capture.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                                 reported_fps=_finite_positive(self._capture.get(cv2.CAP_PROP_FPS)),
                                 declared_frame_count=_finite_positive(self._capture.get(cv2.CAP_PROP_FRAME_COUNT)))
        start = self._clock()
        ok, image = self._capture.read()
        end = self._clock()
        if not ok:
            declared = self.metadata.get("declared_frame_count") or 0
            position = self._capture.get(cv2.CAP_PROP_POS_FRAMES)
            self._capture.release()
            self._capture = None
            self.finished = True
            if declared > 0 and position < declared - 0.5:
                return ReadResult(Status.EXHAUSTED, reason="Video ended before declared frame count (decode/truncation)")
            return ReadResult(Status.EOF)
        self.sequence += 1
        if not valid_image(image):
            return ReadResult(Status.INVALID, reason="Decoded image is not uint8 BGR")
        media_ms = self._capture.get(cv2.CAP_PROP_POS_MSEC)
        frame = ImageFrame(image, self.sequence, f"video:{self.config.video_path}", "VIDEO",
                           self._wall(), "HOST_RECEIPT_UTC", end, (end - start) / 1e6,
                           media_ms / 1000 if np.isfinite(media_ms) and media_ms >= 0 else None)
        return ReadResult(Status.CONNECTED, frame)

    def close(self):
        if self._capture is not None:
            self._capture.release()
            self._capture = None
        self.closed = True


class CameraSource:
    def __init__(self, config, reconnect, device_factory=CameraDevice,
                 monotonic_ns=time.monotonic_ns, wall_ns=time.time_ns):
        self.config, self.reconnect = config, reconnect
        self._factory, self._clock, self._wall = device_factory, monotonic_ns, wall_ns
        self._device = None
        self._attempts = 0
        self._next_attempt = 0
        self._invalid = 0
        self.sequence = 0
        self.closed = False
        self.metadata = {"backend": config.backend, "device_model": None, "evidence_class": "PHYSICAL"}

    @property
    def attempts(self):
        return self._attempts

    def _drop(self):
        if self._device is not None:
            self._device.close()
            self._device = None
        self._invalid = 0
        self._next_attempt = self._clock() + round(self.reconnect.delay_s * 1e9)

    def _failure(self, reason):
        self._drop()
        status = Status.EXHAUSTED if self._attempts >= 1 + self.reconnect.attempts else Status.RECONNECTING
        return ReadResult(status, reason=reason)

    def read(self):
        if self.closed:
            return ReadResult(Status.CLOSED)
        if self._device is None:
            if self._attempts >= 1 + self.reconnect.attempts:
                return ReadResult(Status.EXHAUSTED, reason="Camera reconnect budget exhausted")
            if self._clock() < self._next_attempt:
                return ReadResult(Status.RECONNECTING, reason="Waiting for reconnect interval")
            self._attempts += 1
            try:
                self._device = self._factory(self.config, self.reconnect)
                self.metadata.update(self._device.metadata)
                self.metadata["evidence_class"] = "PHYSICAL"
            except (OSError, RuntimeError, EOFError) as error:
                return self._failure(str(error))
        start = self._clock()
        try:
            ok, image = self._device.read()
        except (OSError, EOFError, RuntimeError) as error:
            return self._failure(f"Camera read failed: {error}")
        end = self._clock()
        if not ok or not valid_image(image):
            self._invalid += 1
            if self._invalid >= self.reconnect.invalid_frame_limit:
                return self._failure("Consecutive invalid frames/disconnection")
            return ReadResult(Status.INVALID, reason="No valid camera image")
        self._invalid = 0
        self.sequence += 1
        frame = ImageFrame(image, self.sequence, f"camera:{self.config.camera_source}",
                           self.metadata["backend"], self._wall(), "HOST_RECEIPT_UTC",
                           end, (end - start) / 1e6)
        return ReadResult(Status.CONNECTED, frame)

    def close(self):
        self._drop()
        self.closed = True


def make_source(config):
    if config.input.mode == "mock":
        return MockSource(config.input)
    if config.input.mode == "video":
        return VideoSource(config.input)
    return CameraSource(config.input, config.reconnect)
