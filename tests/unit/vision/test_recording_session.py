from dataclasses import replace
import json

import cv2
import numpy as np
import pytest

from perception_core.acquisition import MockSource
from perception_core.debug import render
from perception_core.contracts import Status
from perception_core.recording import Recorder, RecordingError, RecordingState, save_frame
from perception_core.session import VisionSession


def test_save_png_preserves_pixels_and_provenance(config):
    frame = MockSource(config.input).read().frame
    first = save_frame(frame, config.captures)
    second = save_frame(frame, config.captures)
    assert first != second
    assert np.array_equal(cv2.imread(str(first)), frame.image)
    metadata = json.loads(first.with_suffix('.json').read_text())
    assert metadata['backend'] == 'MOCK' and metadata['motor_output'] == 'DISABLED'
    assert metadata['exposure_timestamp_known'] is False


def test_failed_writer_is_closed_and_not_marked_recording(config):
    class FailedWriter:
        released = False
        def isOpened(self): return False
        def release(self): self.released = True
    writer = FailedWriter()
    recorder = Recorder(config.recordings, config.recording, writer_factory=lambda *_: writer)
    with pytest.raises(RecordingError):
        recorder.start(MockSource(config.input).read().frame)
    assert recorder.state == RecordingState.ERROR
    assert writer.released and recorder._sidecar is None
    recorder.close()


def test_recording_size_change_stops_and_releases(config):
    source = MockSource(config.input)
    recorder = Recorder(config.recordings, config.recording)
    frame = source.read().frame
    recorder.start(frame)
    recorder.write(frame)
    changed = replace(frame, image=np.zeros((24, 32, 3), np.uint8))
    with pytest.raises(RecordingError, match='size changed'):
        recorder.write(changed)
    assert recorder.state == RecordingState.ERROR
    assert recorder._writer is None and recorder._sidecar is None
    recorder.close()


def test_preview_pause_recording_and_keyboard_state(config):
    source = MockSource(config.input)
    session = VisionSession(config)
    first, second = source.read().frame, source.read().frame
    session.accept(first)
    session.handle_key('r')
    session.handle_key('p')
    session.accept(second)
    assert session.displayed is first and session.latest is second
    assert session.recorder.frames_written == 1
    session.handle_key('s')
    assert len(session.captures) == 1
    assert json.loads(__import__('pathlib').Path(session.captures[0]).with_suffix('.json').read_text())['sequence'] == first.sequence
    session.handle_key('r')
    assert session.recorder.state == RecordingState.IDLE
    session.handle_key('p')
    session.accept(source.read().frame)
    assert session.displayed is session.latest
    old_help = session.show_help
    session.handle_key('h')
    assert session.show_help != old_help
    assert session.handle_key('Q') is False
    session.close()
    session.close()


def test_debug_canvas_without_a_display(config):
    session = VisionSession(config)
    frame = MockSource(config.input).read().frame
    session.accept(frame)
    canvas = render(session, Status.CONNECTED, 'mock')
    assert canvas.shape[1] == frame.image.shape[1]+400
    assert canvas.dtype == np.uint8
    session.close()
