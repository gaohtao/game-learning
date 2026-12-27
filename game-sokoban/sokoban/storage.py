"""按关卡保存最少步数、最少推动次数和通关标记。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def default_record_path() -> Path:
    return Path.home() / ".local" / "share" / "game-sokoban" / "records.json"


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
            if "best_moves" in value:
                moves = int(value["best_moves"])
                if moves >= 0:
                    item["best_moves"] = moves
            if "best_pushes" in value:
                pushes = int(value["best_pushes"])
                if pushes >= 0:
                    item["best_pushes"] = pushes
            if value.get("cleared"):
                item["cleared"] = True
        except (TypeError, ValueError):
            continue
        if item:
            records[str(key)] = item
    return records


def save_records(records: dict[str, dict[str, Any]], path: Path | None = None) -> None:
    target = path or default_record_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def update_record(
    records: dict[str, dict[str, Any]],
    level_index: int,
    moves: int,
    pushes: int,
) -> dict[str, Any]:
    key = str(level_index)
    current = dict(records.get(key, {}))
    best_moves = current.get("best_moves")
    best_pushes = current.get("best_pushes")
    if best_moves is None or moves < int(best_moves):
        current["best_moves"] = int(moves)
    if best_pushes is None or pushes < int(best_pushes):
        current["best_pushes"] = int(pushes)
    current["cleared"] = True
    records[key] = current
    return current
