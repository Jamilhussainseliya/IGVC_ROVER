from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys

import cv2

from perception_core.acquisition import MockSource, VideoSource
from perception_core.app import run
from perception_core.config import load_config
from perception_core.contracts import Status


def _config(tmp_path):
    root = Path(__file__).resolve().parents[3]
    config = load_config(root/'config/vision.yaml', root)
    return replace(config, input=replace(config.input, width=64, height=48, fps=15, mock_frames=12),
                   captures=tmp_path/'captures', recordings=tmp_path/'recordings')


def test_mock_record_replay_and_capture_roundtrip(tmp_path):
    config = _config(tmp_path)
    mock = run(config, headless=True, record=True, save_first=True, unpaced=True)
    assert mock['status'] == 'PASS' and mock['frames'] == 12
    assert mock['resources_released'] and mock['motor_output'] == 'DISABLED'
    assert mock['evidence_class'] == 'MOCK'
    video = Path(mock['recordings'][0])
    assert video.stat().st_size > 0
    sidecar = video.with_suffix('.frames.jsonl')
    records = [json.loads(line) for line in sidecar.read_text().splitlines()]
    assert len(records) == 12 and [r['sequence'] for r in records] == list(range(1,13))
    replay_config = replace(config, input=replace(config.input, mode='video', video_path=video))
    replay = run(replay_config, headless=True, unpaced=True)
    assert replay['status'] == 'PASS' and replay['evidence_class'] == 'REPLAY'
    assert replay['frames'] == 12 and replay['actual_resolution'] == [64,48]
    assert replay['exit_reason'] == 'EOF' and replay['resources_released']
    assert replay['source_metadata']['reported_fps'] == 30


def test_early_exit_closes_source_and_writer(tmp_path):
    config = _config(tmp_path)
    source = MockSource(config.input)
    result = run(config, headless=True, max_frames=2, record=True, unpaced=True, source_factory=lambda _: source)
    assert result['frames'] == 2 and source.closed
    video = cv2.VideoCapture(result['recordings'][0])
    try:
        assert video.isOpened() and video.get(cv2.CAP_PROP_FRAME_COUNT) == 2
    finally:
        video.release()


def test_source_error_still_releases_resources(tmp_path):
    config = _config(tmp_path)
    class BrokenSource:
        closed = False
        metadata = {}
        def read(self): raise OSError('injected input failure')
        def close(self): self.closed = True
    source = BrokenSource()
    result = run(config, headless=True, source_factory=lambda _: source)
    assert result['status'] == 'FAIL' and source.closed
    assert 'injected input failure' in result['errors'][0]


def test_zero_frame_run_reports_failure_explicitly(tmp_path):
    config = _config(tmp_path)
    class Empty:
        closed = False
        metadata = {}
        def read(self):
            from perception_core.contracts import ReadResult
            return ReadResult(Status.EOF)
        def close(self): self.closed = True
    result = run(config, headless=True, source_factory=lambda _: Empty())
    assert result['status'] == 'FAIL'
    assert 'No valid input frames received' in result['errors']


def test_gui_quit_closes_input_writer_and_window(tmp_path, monkeypatch):
    from perception_core import app
    config = _config(tmp_path)
    destroyed = []
    monkeypatch.setattr(app, 'open_window', lambda _: 'test-preview')
    monkeypatch.setattr(cv2, 'resizeWindow', lambda *args: None)
    monkeypatch.setattr(cv2, 'imshow', lambda *args: None)
    monkeypatch.setattr(cv2, 'waitKey', lambda _: ord('q'))
    monkeypatch.setattr(cv2, 'destroyAllWindows', lambda: destroyed.append(True))
    result = run(config, headless=False, record=True, unpaced=True)
    assert result['exit_reason'] == 'QUIT' and result['frames'] == 1
    assert result['resources_released'] and destroyed == [True]
    assert result['events'][-1]['event'] == 'quit_requested'


def test_imports_do_not_open_devices_or_require_ros():
    program = """
import cv2, importlib
def forbidden(*args, **kwargs):
    raise AssertionError('implicit device access')
cv2.VideoCapture = forbidden
for name in ['perception_core', 'perception_core.config', 'perception_core.acquisition',
             'perception_core.acquisition.discovery', 'perception_core.recording',
             'perception_core.session', 'perception_core.app']:
    importlib.import_module(name)
import sys
assert not any(n == 'rclpy' or n.startswith('rclpy.') or n == 'serial' for n in sys.modules)
"""
    completed = subprocess.run([sys.executable, '-B', '-c', program], capture_output=True, text=True, timeout=20)
    assert completed.returncode == 0, completed.stderr
