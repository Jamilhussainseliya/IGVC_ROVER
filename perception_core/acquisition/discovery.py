"""Bounded camera probes; source indices are never labeled as assumed models."""
from dataclasses import replace
import json
from pathlib import Path
import platform
import subprocess

from .device import CameraDevice, available_backends
from ..contracts import valid_image


def os_camera_inventory():
    if platform.system() == "Linux":
        return {"devices": [{"path": str(p)} for p in sorted(Path('/dev').glob('video*'))],
                "index_name_mapping_verified": False}
    if platform.system() != "Windows":
        return {"devices": [], "reason": "Unsupported OS inventory", "index_name_mapping_verified": False}
    command = "Get-PnpDevice -PresentOnly | Where-Object { $_.Class -in @('Camera','Image') } | Select-Object FriendlyName,InstanceId,Status | ConvertTo-Json -Compress"
    try:
        result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                                capture_output=True, text=True, timeout=15,
                                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if result.returncode:
            return {"devices": [], "reason": result.stderr.strip(), "index_name_mapping_verified": False}
        devices = json.loads(result.stdout) if result.stdout.strip() else []
        return {"devices": devices if isinstance(devices, list) else [devices], "index_name_mapping_verified": False}
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        return {"devices": [], "reason": str(error), "index_name_mapping_verified": False}


def enumerate_cameras(config, maximum=4):
    if type(maximum) is not int or not 1 <= maximum <= 16:
        raise ValueError("Probe count must be an integer from 1 to 16")
    results = []
    for index in range(maximum):
        device = None
        try:
            device = CameraDevice(replace(config.input, camera_source=index), config.reconnect)
            ok, image = device.read()
            results.append({"source": index, "available": bool(ok and valid_image(image)),
                            "actual_resolution": [image.shape[1], image.shape[0]] if ok and valid_image(image) else None,
                            **device.metadata})
        except (OSError, RuntimeError, EOFError) as error:
            results.append({"source": index, "available": False, "reason": str(error)})
        finally:
            if device is not None:
                device.close()
    return {"backends_available": available_backends(), "cameras": results,
            "os_inventory": os_camera_inventory(),
            "note": "OS names are not assumed mapped to OpenCV indices; device model requires verification."}
