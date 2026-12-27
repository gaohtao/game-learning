"""按棋盘和难度保存最佳分数与最佳时间。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def default_record_path() -> Path:
    return Path.home() / ".local" / "share" / "game-minesweeper" / "records.json"


def record_key(size: str, difficulty: str) -> str:
    return f"{size}-{difficulty}"


def empty_records() -> dict[str, dict[str, Any]]:
    return {}


def load_records(path: Path | None = None) -> dict[str, dict[str, Any]]:
    target = path or default_record_path()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return empty_records()
    if not isinstance(data, dict):
        return empty_records()
    records: dict[str, dict[str, Any]] = {}
    for key, value in data.items():
        if not isinstance(value, dict):
            continue
        item: dict[str, Any] = {}
        try:
            if "best_score" in value:
                score = int(value["best_score"])
                if score >= 0:
                    item["best_score"] = score
            if "best_time" in value:
                elapsed = float(value["best_time"])
                if elapsed >= 0:
                    item["best_time"] = elapsed
        except (TypeError, ValueError):
            continue
        if item:
            records[str(key)] = item
    return records


def save_records(records: dict[str, dict[str, Any]], path: Path | None = None) -> None:
    target = path or default_record_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def get_record(records: dict[str, dict[str, Any]], size: str, difficulty: str) -> dict[str, Any]:
    return dict(records.get(record_key(size, difficulty), {}))


def update_record(
    records: dict[str, dict[str, Any]],
    size: str,
    difficulty: str,
    score: int,
    elapsed: float,
) -> dict[str, Any]:
    key = record_key(size, difficulty)
    current = dict(records.get(key, {}))
    best_score = current.get("best_score")
    best_time = current.get("best_time")
    if best_score is None or score > int(best_score):
        current["best_score"] = int(score)
    if best_time is None or elapsed < float(best_time):
        current["best_time"] = float(elapsed)
    records[key] = current
    return current
