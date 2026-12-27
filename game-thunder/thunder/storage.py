"""保存最高分和最高关卡。"""

from __future__ import annotations

import json
from pathlib import Path


def default_record_path() -> Path:
    return Path.home() / ".local" / "share" / "game-thunder" / "records.json"


def load_records(path: Path | None = None) -> dict[str, int]:
    target = path or default_record_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        score = int(data.get("best_score", 0))
        level = int(data.get("best_level", 1))
        return {
            "best_score": score if score >= 0 else 0,
            "best_level": min(5, max(1, level)),
        }
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return {"best_score": 0, "best_level": 1}


def save_records(best_score: int, best_level: int, path: Path | None = None) -> None:
    target = path or default_record_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {"best_score": int(best_score), "best_level": int(best_level)}
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
