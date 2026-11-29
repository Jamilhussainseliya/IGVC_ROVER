from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from perception_core import app
from perception_core.acquisition import discovery


@pytest.mark.parametrize('source', ['999', '-1', '/dev/video-invalid', 'http://invalid'])
def test_cli_rejects_invalid_camera_override_without_opening(source, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Invalid CLI must not open a source')
    monkeypatch.setattr(app, 'run', forbidden)
    with pytest.raises(SystemExit) as error:
        app.main(['--mode', 'camera', '--source', source, '--headless'])
    assert error.value.code == 2


def test_discovery_closes_all_probes_even_on_read_error(config, monkeypatch):
    devices = []
    class Probe:
        def __init__(self, input_config, reconnect):
            self.index = input_config.camera_source
            self.closed = False
            self.metadata = {'backend': 'FAKE', 'device_model': None}
            devices.append(self)
        def read(self):
            if self.index:
                raise TimeoutError('fake deadline')
            return True, np.zeros((48,64,3), np.uint8)
        def close(self): self.closed = True
    monkeypatch.setattr(discovery, 'CameraDevice', Probe)
    monkeypatch.setattr(discovery, 'os_camera_inventory', lambda: {'devices': []})
    result = discovery.enumerate_cameras(config, 2)
    assert result['cameras'][0]['actual_resolution'] == [64,48]
    assert result['cameras'][1]['available'] is False
    assert all(device.closed for device in devices)
    assert result['cameras'][0]['device_model'] is None
