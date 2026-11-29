"""Explicitly opened mock, local-video and bounded camera inputs."""
from .sources import CameraSource, MockSource, VideoSource, make_source

__all__ = ["CameraSource", "MockSource", "VideoSource", "make_source"]
