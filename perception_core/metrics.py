"""Delivery FPS from monotonic receipts, independent of requested camera FPS."""
from collections import deque


class FPSMeter:
    def __init__(self, window=60):
        if type(window) is not int or window < 2:
            raise ValueError("FPS window must contain at least two samples")
        self._samples = deque(maxlen=window)

    def update(self, timestamp_ns):
        if self._samples and timestamp_ns <= self._samples[-1]:
            self._samples.clear()
        self._samples.append(timestamp_ns)
        return self.fps

    @property
    def fps(self):
        if len(self._samples) < 2:
            return 0.0
        elapsed = (self._samples[-1] - self._samples[0]) / 1e9
        return (len(self._samples) - 1) / elapsed if elapsed > 0 else 0.0
