"""保存胜场。"""

from __future__ import annotations

import json
from pathlib import Path


def default_record_path() -> Path:
    return Path.home() / ".local" / "share" / "game-doudizhu" / "records.json"


def load_wins(path: Path | None = None) -> int:
    target = path or default_record_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        wins = int(data.get("wins", 0))
        return wins if wins >= 0 else 0
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0


def save_wins(wins: int, path: Path | None = None) -> None:
    target = path or default_record_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"wins": int(wins)}, ensure_ascii=False, indent=2), encoding="utf-8")
