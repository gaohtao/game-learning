"""最高分本地读写。"""

from __future__ import annotations

import json
from pathlib import Path


def default_score_path() -> Path:
    return Path.home() / ".local" / "share" / "game-2048" / "best_score.json"


def load_best_score(path: Path | None = None) -> int:
    target = path or default_score_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        score = int(data.get("best_score", 0))
        return score if score >= 0 else 0
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0


def save_best_score(score: int, path: Path | None = None) -> None:
    target = path or default_score_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {"best_score": int(score)}
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
