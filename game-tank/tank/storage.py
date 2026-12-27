"""保存最高到达关卡和最高分。"""

from __future__ import annotations

import json
from pathlib import Path


def default_record_path() -> Path:
    return Path.home() / ".local" / "share" / "game-tank" / "records.json"


def load_records(path: Path | None = None) -> dict[str, int]:
    target = path or default_record_path()
    data = {"best_level": 0, "best_score": 0}
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return data
    if not isinstance(raw, dict):
        return data
    for key in data:
        try:
            value = int(raw.get(key, 0))
        except (TypeError, ValueError):
            continue
        if value >= 0:
            data[key] = value
    return data


def save_records(records: dict[str, int], path: Path | None = None) -> None:
    target = path or default_record_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
