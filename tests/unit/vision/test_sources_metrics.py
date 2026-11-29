from dataclasses import replace
from itertools import count

import numpy as np
import pytest

from perception_core.acquisition import CameraSource, MockSource, VideoSource
from perception_core.contracts import Status
from perception_core.metrics import FPSMeter


class FakeDevice:
    def __init__(self, frames):
        self.frames = iter(frames)
        self.closed = False
        self.metadata = {'backend': 'FAKE_CAMERA'}

    def read(self):
        value = next(self.frames, (False, None))
        if isinstance(value, Exception):
            raise value
        return value

    def close(self):
        self.closed = True


def test_mock_frames_are_deterministic_and_timed(config):
    a, b = MockSource(config.input), MockSource(config.input)
    for number in range(12):
        first, second = a.read(), b.read()
        assert first.status == Status.CONNECTED
        assert np.array_equal(first.frame.image, second.frame.image)
        assert first.frame.sequence == number+1
        assert first.frame.acquisition_timestamp_ns == round(number/15*1e9)
        assert not first.frame.exposure_timestamp_known
    assert a.read().status == Status.EOF
    a.close()
    a.close()
    assert a.read().status == Status.CLOSED


def test_missing_camera_budget_is_bounded(config):
    calls = []
    def missing(*args):
        calls.append(1)
        raise OSError('missing camera')
    source = CameraSource(config.input, config.reconnect, device_factory=missing)
    results = [source.read() for _ in range(12)]
    assert len(calls) == 1 + config.reconnect.attempts
    assert results[-1].status == Status.EXHAUSTED
    assert all(result.frame is None for result in results)
    source.close()


def test_long_mock_run_does_not_overflow_numpy_integer(config):
    source = MockSource(replace(config.input, mock_frames=1000000))
    source.sequence = 999999
    assert source.read().status == Status.CONNECTED
    assert source.read().status == Status.EOF


def test_disconnect_invalid_frame_threshold_and_reconnect(config):
    image = np.zeros((48, 64, 3), np.uint8)
    first = FakeDevice([(True, image), (True, np.zeros((2, 2))), (False, None), (False, None)])
    second = FakeDevice([(True, image)])
    devices = iter([first, second])
    source = CameraSource(config.input, config.reconnect, device_factory=lambda *_: next(devices))
    assert source.read().status == Status.CONNECTED
    assert source.read().status == Status.INVALID
    assert source.read().status == Status.INVALID
    assert source.read().status == Status.RECONNECTING
    assert first.closed
    recovered = source.read()
    assert recovered.status == Status.CONNECTED
    assert recovered.frame.sequence == 2
    assert recovered.frame.timestamp_domain == 'HOST_RECEIPT_UTC'
    source.close()
    assert second.closed
    assert source.read().status == Status.CLOSED


def test_stalled_device_timeout_does_not_return_a_stale_frame(config):
    device = FakeDevice([TimeoutError('deadline exceeded')])
    source = CameraSource(config.input, replace(config.reconnect, attempts=0), device_factory=lambda *_: device)
    result = source.read()
    assert result.status == Status.EXHAUSTED and result.frame is None
    assert device.closed


def test_reconnect_interval_uses_monotonic_time(config):
    now = [0]
    calls = []
    def missing(*_):
        calls.append(1)
        raise OSError('missing')
    source = CameraSource(config.input, replace(config.reconnect, delay_s=1), device_factory=missing, monotonic_ns=lambda: now[0])
    source.read()
    source.read()
    assert len(calls) == 1
    now[0] = 1_000_000_000
    source.read()
    assert len(calls) == 2
    source.close()


def test_host_read_latency_and_receipt_are_not_claimed_exposure(config):
    image = np.zeros((48, 64, 3), np.uint8)
    clock = count(0, 5_000_000)
    device = FakeDevice([(True, image)])
    source = CameraSource(config.input, config.reconnect, device_factory=lambda *_: device,
                          monotonic_ns=lambda: next(clock), wall_ns=lambda: 123456)
    frame = source.read().frame
    assert frame.read_duration_ms == 5
    assert frame.acquisition_timestamp_ns == 123456
    assert frame.timestamp_domain == 'HOST_RECEIPT_UTC'
    assert frame.exposure_timestamp_known is False
    source.close()


def test_fps_uses_intervals_and_handles_clock_reset():
    meter = FPSMeter(3)
    assert meter.update(0) == 0
    assert meter.update(100_000_000) == pytest.approx(10)
    assert meter.update(200_000_000) == pytest.approx(10)
    assert meter.update(400_000_000) == pytest.approx(2/0.3)
    assert meter.update(1) == 0
    assert meter.update(1) == 0


def test_video_open_failure_releases_capture(config):
    class Missing:
        released = False
        def isOpened(self): return False
        def release(self): self.released = True
    capture = Missing()
    source = VideoSource(config.input, capture_factory=lambda *_: capture)
    assert source.read().status == Status.EXHAUSTED
    assert capture.released
    assert source.closed


def test_unknown_video_properties_remain_json_safe(config):
    import json
    class Capture:
        def isOpened(self): return True
        def get(self, prop): return float('nan')
        def read(self): return True, np.zeros((48,64,3), np.uint8)
        def release(self): pass
    source = VideoSource(config.input, capture_factory=lambda _: Capture())
    result = source.read()
    assert result.frame.media_timestamp_s is None
    assert source.metadata['reported_fps'] is None
    json.dumps(source.metadata, allow_nan=False)
    source.close()
