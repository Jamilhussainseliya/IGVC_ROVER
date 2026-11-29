"""Strict portable vision configuration; actuator enabling is unsupported."""
from dataclasses import dataclass
import math
from pathlib import Path
import re

import yaml


class ConfigurationError(ValueError):
    pass


class _UniqueLoader(yaml.SafeLoader):
    pass


def _mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in result:
            raise ConfigurationError(f"Duplicate YAML key: {key}")
        result[key] = loader.construct_object(value_node)
    return result


_UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def _keys(value, expected, name):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ConfigurationError(f"{name}: expected exactly {sorted(expected)}")


def _number(value, low, high, name, integer=False):
    if type(value) not in ((int,) if integer else (int, float)) or not math.isfinite(value) or not low <= value <= high:
        raise ConfigurationError(f"{name}: expected {'integer' if integer else 'finite number'} in [{low}, {high}]")


@dataclass(frozen=True)
class InputConfig:
    mode: str
    camera_source: int | str
    backend: str
    width: int
    height: int
    fps: float
    video_path: Path | None
    mock_frames: int


@dataclass(frozen=True)
class ReconnectConfig:
    attempts: int
    delay_s: float
    invalid_frame_limit: int
    open_timeout_s: float
    read_timeout_s: float


@dataclass(frozen=True)
class RecordingConfig:
    codec: str
    extension: str
    fps: float


@dataclass(frozen=True)
class DebugConfig:
    title: str
    show_help: bool
    fps_window: int


@dataclass(frozen=True)
class VisionConfig:
    input: InputConfig
    reconnect: ReconnectConfig
    recording: RecordingConfig
    captures: Path
    recordings: Path
    debug: DebugConfig


def parse_config(data: dict, root: Path) -> VisionConfig:
    root = root.resolve()
    _keys(data, {"schema_version", "motor_output_enabled", "input", "reconnect", "recording", "output", "debug"}, "root")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ConfigurationError("Unsupported schema_version")
    if data["motor_output_enabled"] is not False:
        raise ConfigurationError("Motor output must remain disabled")
    value = data["input"]
    _keys(value, {"mode", "camera_source", "backend", "width", "height", "fps", "video_path", "mock_frames"}, "input")
    if value["mode"] not in {"mock", "video", "camera"} or value["backend"] not in {"auto", "dshow", "msmf", "v4l2"}:
        raise ConfigurationError("Unsupported input mode/backend")
    source = value["camera_source"]
    if not ((type(source) is int and 0 <= source <= 255) or (isinstance(source, str) and re.fullmatch(r"/dev/video\d+", source))):
        raise ConfigurationError("camera_source must be an index or /dev/videoN")
    for key in ["width", "height"]:
        _number(value[key], 1, 8192, key, True)
    _number(value["fps"], 0.1, 240, "fps")
    _number(value["mock_frames"], 1, 1000000, "mock_frames", True)
    video = value["video_path"]
    if video is not None and (not isinstance(video, str) or not video or "://" in video):
        raise ConfigurationError("video_path must be a local file path")
    path = ((root / video).resolve() if video else None)
    if value["mode"] == "video" and (path is None or not path.is_file()):
        raise ConfigurationError("video mode requires an existing local video file")
    input_config = InputConfig(value["mode"], source, value["backend"], value["width"], value["height"], float(value["fps"]), path, value["mock_frames"])
    rec = data["reconnect"]
    _keys(rec, {"attempts", "delay_s", "invalid_frame_limit", "open_timeout_s", "read_timeout_s"}, "reconnect")
    _number(rec["attempts"], 0, 20, "attempts", True)
    _number(rec["delay_s"], 0, 30, "delay_s")
    _number(rec["invalid_frame_limit"], 1, 100, "invalid_frame_limit", True)
    for key in ["open_timeout_s", "read_timeout_s"]:
        _number(rec[key], 0.1, 60, key)
    reconnect = ReconnectConfig(**rec)
    recording = data["recording"]
    _keys(recording, {"codec", "extension", "fps"}, "recording")
    if recording["codec"] not in {"MJPG", "XVID", "mp4v"} or recording["extension"] not in {".avi", ".mp4"}:
        raise ConfigurationError("Unsupported recording codec/container")
    if (recording["codec"] in {"MJPG", "XVID"}) != (recording["extension"] == ".avi"):
        raise ConfigurationError("Recording codec/container mismatch")
    _number(recording["fps"], 0.1, 240, "recording.fps")
    output = data["output"]
    _keys(output, {"captures", "recordings"}, "output")
    outputs = {}
    for key, raw in output.items():
        if not isinstance(raw, str) or not raw:
            raise ConfigurationError(f"output.{key}: required path")
        resolved = (root / raw).resolve()
        if not resolved.is_relative_to(root / "data"):
            raise ConfigurationError("Outputs must stay under the project data directory")
        outputs[key] = resolved
    debug = data["debug"]
    _keys(debug, {"title", "show_help", "fps_window"}, "debug")
    if not isinstance(debug["title"], str) or not debug["title"].strip() or type(debug["show_help"]) is not bool:
        raise ConfigurationError("Invalid debug title/show_help")
    _number(debug["fps_window"], 2, 600, "fps_window", True)
    return VisionConfig(input_config, reconnect, RecordingConfig(**recording), outputs["captures"], outputs["recordings"], DebugConfig(**debug))


def load_config(path: Path, root: Path) -> VisionConfig:
    try:
        return parse_config(yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueLoader), root)
    except (yaml.YAMLError, OSError, TypeError) as error:
        raise ConfigurationError(str(error)) from error
