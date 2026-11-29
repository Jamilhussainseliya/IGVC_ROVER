from dataclasses import replace
from pathlib import Path

import pytest

from perception_core.config import load_config


@pytest.fixture
def config(tmp_path):
    root = Path(__file__).resolve().parents[3]
    value = load_config(root / 'config/vision.yaml', root)
    return replace(value, input=replace(value.input, width=64, height=48, fps=15.0, mock_frames=12),
                   captures=tmp_path/'captures', recordings=tmp_path/'recordings',
                   reconnect=replace(value.reconnect, delay_s=0))
