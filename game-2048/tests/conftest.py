import os
from pathlib import Path

import pytest

# 功能测试在无交互需求时使用虚拟显示，避免抢占桌面焦点。
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")


@pytest.fixture
def score_path(tmp_path: Path) -> Path:
    return tmp_path / "best_score.json"
