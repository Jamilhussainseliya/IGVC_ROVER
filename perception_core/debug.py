"""OpenCV debug canvas; renders data only, with no actuator interfaces."""
import cv2
import numpy as np
import os
import platform


def open_window(title):
    """Keep OpenCV's internal key ASCII; set the visible Win32 caption as Unicode."""
    identifier = f"AEGISDRIVE_PREVIEW_{os.getpid()}"
    cv2.namedWindow(identifier, cv2.WINDOW_NORMAL)
    try:
        if platform.system() == 'Windows':
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.WinDLL('user32', use_last_error=True)
            user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
            user32.FindWindowW.restype = wintypes.HWND
            user32.SetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPCWSTR]
            user32.SetWindowTextW.restype = wintypes.BOOL
            handle = user32.FindWindowW(None, identifier)
            if not handle or not user32.SetWindowTextW(handle, title):
                raise RuntimeError('Could not set the Unicode preview title')
        else:
            cv2.setWindowTitle(identifier, title)
        return identifier
    except BaseException:
        cv2.destroyWindow(identifier)
        raise


def render(session, status, source):
    frame = session.displayed
    image = frame.image.copy() if frame is not None else np.zeros((480, 640, 3), np.uint8)
    height, width = image.shape[:2]
    canvas = cv2.copyMakeBorder(image, 0, max(0, 420-height), 0, 400, cv2.BORDER_CONSTANT, value=(22, 25, 30))
    x = width + 12
    latest = session.latest
    resolution = f"{latest.image.shape[1]} x {latest.image.shape[0]}" if latest is not None else "UNKNOWN"
    latency = f"{latest.read_duration_ms:.2f} ms (host read)" if latest is not None else "UNKNOWN"
    rows = ["AEGISDRIVE VISION v0.1", f"Mode: {session.config.input.mode.upper()}",
            f"Source: {source}", f"Connection: {status.value}", f"Actual frame: {resolution}",
            f"Delivery FPS: {session.fps.fps:.2f}", f"Read latency: {latency}",
            "Exposure latency: UNKNOWN", f"Frames: {session.frame_count}",
            f"Recording: {session.recorder.state.value}", f"Preview: {'PAUSED' if session.paused else 'RUNNING'}",
            "MOTOR OUTPUT: DISABLED"]
    if session.show_help:
        rows += ["Q quit | S save frame", "R record | P pause preview", "H toggle controls"]
    if session.last_error:
        rows.append("ERROR: " + session.last_error[:40])
    for index, text in enumerate(rows):
        color = (90, 230, 140) if "DISABLED" in text else (225, 230, 235)
        cv2.putText(canvas, text[:48], (x, 25 + index*25), cv2.FONT_HERSHEY_SIMPLEX, 0.49, color, 1, cv2.LINE_AA)
    return canvas
