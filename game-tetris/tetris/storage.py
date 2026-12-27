"""按模式保存最高分。"""

from __future__ import annotations

import json
from pathlib import Path

from tetris.pieces import CLASSIC, EXTENDED


def default_score_path() -> Path:
    return Path.home() / ".local" / "share" / "game-tetris" / "best_scores.json"


def empty_scores() -> dict[str, int]:
    return {CLASSIC: 0, EXTENDED: 0}


def load_best_scores(path: Path | None = None) -> dict[str, int]:
    target = path or default_score_path()
    scores = empty_scores()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return scores
    if not isinstance(data, dict):
        return scores
    for mode in (CLASSIC, EXTENDED):
        try:
            value = int(data.get(mode, 0))
        except (TypeError, ValueError):
            continue
        if value >= 0:
            scores[mode] = value
    return scores


def save_best_scores(scores: dict[str, int], path: Path | None = None) -> None:
    target = path or default_score_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {mode: int(scores.get(mode, 0)) for mode in (CLASSIC, EXTENDED)}
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
