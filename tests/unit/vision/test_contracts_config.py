from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
import yaml

from perception_core.config import ConfigurationError, load_config, parse_config
from perception_core.contracts import ImageFrame, valid_image


@pytest.fixture
def raw():
    return yaml.safe_load((Path(__file__).resolve().parents[3]/'config/vision.yaml').read_text(encoding='utf-8'))


@pytest.mark.parametrize('image', [None, np.zeros((0, 3, 3), np.uint8), np.zeros((2, 3), np.uint8),
                                  np.zeros((2, 3, 4), np.uint8), np.zeros((2, 3, 3), np.float32)])
def test_invalid_images_are_not_frame_objects(image):
    assert not valid_image(image)
    with pytest.raises(ValueError):
        ImageFrame(image, 1, 'mock:test', 'MOCK', 0, 'SYNTHETIC', 0, 0)


def test_valid_config_has_no_motor_output(raw, tmp_path):
    config = parse_config(raw, tmp_path)
    assert config.input.mode == 'mock'
    assert config.input.width == 640 and config.input.height == 480
    assert config.input.fps == 30
    assert config.captures.is_relative_to(tmp_path/'data')


@pytest.mark.parametrize('section,key,value', [
    (None, 'motor_output_enabled', True), (None, 'schema_version', True),
    ('input', 'fps', 0), ('input', 'fps', float('nan')), ('input', 'width', True),
    ('input', 'backend', 'serial'), ('input', 'camera_source', True),
    ('input', 'camera_source', 'http://example.invalid/camera'),
    ('input', 'video_path', 'rtsp://example.invalid/video'),
    ('output', 'captures', '../outside'), ('reconnect', 'attempts', -1),
    ('reconnect', 'read_timeout_s', 0), ('recording', 'extension', '.mp4'),
    ('debug', 'show_help', 'yes'),
])
def test_configuration_rejects_unsafe_or_invalid_values(raw, tmp_path, section, key, value):
    bad = deepcopy(raw)
    (bad if section is None else bad[section])[key] = value
    with pytest.raises(ConfigurationError):
        parse_config(bad, tmp_path)


def test_unknown_field_is_rejected(raw, tmp_path):
    raw['input']['actuator'] = 'not-supported'
    with pytest.raises(ConfigurationError):
        parse_config(raw, tmp_path)


def test_video_requires_a_local_existing_file(raw, tmp_path):
    raw['input']['mode'] = 'video'
    raw['input']['video_path'] = 'missing.avi'
    with pytest.raises(ConfigurationError):
        parse_config(raw, tmp_path)


def test_duplicate_yaml_keys_rejected(tmp_path):
    path = tmp_path/'duplicate.yaml'
    path.write_text('schema_version: 1\nschema_version: 1\n', encoding='utf-8')
    with pytest.raises(ConfigurationError, match='Duplicate'):
        load_config(path, tmp_path)
