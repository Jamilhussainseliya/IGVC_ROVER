"""Image contracts independent of ROS message types."""
from dataclasses import dataclass
from enum import Enum
from typing import Any

import numpy as np


class Status(str, Enum):
    CONNECTED = "CONNECTED"
    INVALID = "INVALID_FRAME"
    RECONNECTING = "RECONNECTING"
    EXHAUSTED = "EXHAUSTED"
    EOF = "EOF"
    CLOSED = "CLOSED"


def valid_image(image: Any) -> bool:
    return (isinstance(image, np.ndarray) and image.dtype == np.uint8
            and image.ndim == 3 and image.shape[2] == 3
            and image.shape[0] > 0 and image.shape[1] > 0)


@dataclass(frozen=True)
class ImageFrame:
    image: np.ndarray
    sequence: int
    source_id: str
    backend: str
    acquisition_timestamp_ns: int
    timestamp_domain: str
    receipt_monotonic_ns: int
    read_duration_ms: float
    media_timestamp_s: float | None = None
    exposure_timestamp_known: bool = False
    calibration_id: str | None = None
    frame_id: str = "camera_optical_frame"
    encoding: str = "bgr8"

    def __post_init__(self):
        if not valid_image(self.image):
            raise ValueError("ImageFrame requires a nonempty uint8 HxWx3 BGR image")

    def metadata(self) -> dict:
        evidence = {"mock": "MOCK", "video": "REPLAY", "camera": "PHYSICAL"}.get(self.source_id.split(':')[0], "UNKNOWN")
        return {"schema_version": 1, "source_id": self.source_id, "evidence_class": evidence,
                "sequence": self.sequence, "backend": self.backend,
                "frame_id": self.frame_id, "encoding": self.encoding,
                "width": self.image.shape[1], "height": self.image.shape[0],
                "acquisition_timestamp_ns": self.acquisition_timestamp_ns,
                "timestamp_domain": self.timestamp_domain,
                "exposure_timestamp_known": self.exposure_timestamp_known,
                "receipt_monotonic_ns": self.receipt_monotonic_ns,
                "read_duration_ms": self.read_duration_ms,
                "media_timestamp_s": self.media_timestamp_s,
                "calibration_id": self.calibration_id,
                "motor_output": "DISABLED"}


@dataclass(frozen=True)
class ReadResult:
    status: Status
    frame: ImageFrame | None = None
    reason: str = ""
