"""Isolate native camera calls so a stalled driver cannot hang the preview."""
import multiprocessing as mp
import os
import platform

import cv2


BACKENDS = {"auto": cv2.CAP_ANY, "dshow": cv2.CAP_DSHOW,
            "msmf": cv2.CAP_MSMF, "v4l2": cv2.CAP_V4L2}


def available_backends() -> list[str]:
    result = ["auto"]
    for name, identifier in BACKENDS.items():
        if name != "auto" and cv2.videoio_registry.hasBackend(identifier):
            result.append(name)
    return result


def _finite_positive(value):
    import math
    return float(value) if math.isfinite(value) and value > 0 else None


def _camera_worker(connection, settings):
    capture = None
    try:
        source, backend, width, height, fps = settings
        if backend == "msmf":
            # This process-local OpenCV option avoids slow hardware-transform startup.
            os.environ.setdefault("OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS", "0")
        if backend in {"dshow", "msmf"} and platform.system() != "Windows":
            raise RuntimeError("Windows backend requested on another platform")
        if backend == "v4l2" and platform.system() != "Linux":
            raise RuntimeError("V4L2 requires Linux")
        capture = cv2.VideoCapture(source, BACKENDS[backend])
        if not capture.isOpened():
            raise RuntimeError("Camera could not be opened")
        applied = {"width": capture.set(cv2.CAP_PROP_FRAME_WIDTH, width),
                   "height": capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height),
                   "fps": capture.set(cv2.CAP_PROP_FPS, fps)}
        metadata = {"backend": capture.getBackendName(),
                    "reported_width": _finite_positive(capture.get(cv2.CAP_PROP_FRAME_WIDTH)),
                    "reported_height": _finite_positive(capture.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                    "reported_fps": _finite_positive(capture.get(cv2.CAP_PROP_FPS)),
                    "property_set_accepted": applied,
                    "device_model": None}
        connection.send(("opened", metadata))
        while True:
            request = connection.recv()
            if request == "close":
                break
            if request != "read":
                raise RuntimeError("Unknown camera worker request")
            ok, image = capture.read()
            connection.send(("frame", (ok, image)))
    except (EOFError, BrokenPipeError):
        pass
    except Exception as error:
        try:
            connection.send(("error", f"{type(error).__name__}: {error}"))
        except (EOFError, BrokenPipeError, OSError):
            pass
    finally:
        if capture is not None:
            capture.release()
        connection.close()


class CameraDevice:
    """Camera-only subprocess with bounded open/read/cleanup deadlines."""

    def __init__(self, config, reconnect):
        self._connection = None
        self._process = None
        self._read_timeout = reconnect.read_timeout_s
        self.metadata = {}
        backend = config.backend
        if backend == "auto":
            backend = {"Windows": "dshow", "Linux": "v4l2"}.get(platform.system(), "auto")
        context = mp.get_context("spawn")
        parent, child = context.Pipe()
        self._connection = parent
        self._process = context.Process(
            target=_camera_worker,
            args=(child, (config.camera_source, backend, config.width, config.height, config.fps)),
            daemon=True,
        )
        try:
            self._process.start()
            child.close()
            kind, payload = self._receive(reconnect.open_timeout_s)
            if kind != "opened":
                raise OSError(str(payload))
            self.metadata = payload
        except BaseException:
            child.close()
            self.close()
            raise

    def _receive(self, timeout):
        if self._connection is None or not self._connection.poll(timeout):
            raise TimeoutError("Camera worker deadline exceeded")
        kind, payload = self._connection.recv()
        if kind == "error":
            raise OSError(payload)
        return kind, payload

    def read(self):
        if self._connection is None:
            raise OSError("Camera device is closed")
        self._connection.send("read")
        kind, payload = self._receive(self._read_timeout)
        if kind != "frame":
            raise OSError("Invalid camera response")
        return payload

    def close(self):
        connection, process = self._connection, self._process
        self._connection = None
        self._process = None
        if connection is not None:
            try:
                connection.send("close")
            except (OSError, BrokenPipeError, EOFError):
                pass
        if process is not None and process.pid is not None:
            process.join(0.5)
            if process.is_alive():
                process.terminate()
                process.join(1.0)
            if process.is_alive():
                process.kill()
                process.join(1.0)
            process.close()
        if connection is not None:
            connection.close()
