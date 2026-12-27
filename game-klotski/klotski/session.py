"""一局华容道：开局、步数、悔棋栈和通关记录。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from klotski.board import State, apply_move, can_move, is_won
from klotski.layouts import LAYOUT_COUNT, LAYOUTS
from klotski.storage import load_records, save_records, update_record


@dataclass
class Snapshot:
    state: State
    moves: int


class GameSession:
    def __init__(
        self,
        record_path: Path | None = None,
        persist: bool = True,
    ) -> None:
        self.record_path = record_path
        self.persist = persist
        self.records = load_records(record_path)
        self.layout_index = 1
        self.layout_name = LAYOUTS[0][0]
        self.start_state = LAYOUTS[0][1]
        self.state = self.start_state
        self.moves = 0
        self.history: list[Snapshot] = []
        self.won = False

    def start(self, layout_index: int = 1) -> None:
        if not 1 <= layout_index <= LAYOUT_COUNT:
            raise ValueError(f"开局编号超出范围: {layout_index}")
        self.layout_index = layout_index
        self.layout_name, self.start_state = LAYOUTS[layout_index - 1]
        self.state = self.start_state
        self.moves = 0
        self.history = []
        self.won = False

    def current_record(self) -> dict[str, Any]:
        return dict(self.records.get(str(self.layout_index), {}))

    def can_undo(self) -> bool:
        return bool(self.history)

    def undo(self) -> bool:
        if not self.history or self.won:
            return False
        snap = self.history.pop()
        self.state = snap.state
        self.moves = snap.moves
        return True

    def move(self, pid: int, direction: str) -> bool:
        if self.won:
            return False
        if not can_move(self.state, pid, direction):
            return False
        self.history.append(Snapshot(state=self.state, moves=self.moves))
        self.state = apply_move(self.state, pid, direction)
        self.moves += 1
        if is_won(self.state):
            self.won = True
            self._save_win_record()
        return True

    def has_next_layout(self) -> bool:
        return self.layout_index < LAYOUT_COUNT

    def cleared_count(self) -> int:
        return sum(1 for item in self.records.values() if item.get("cleared"))

    def _save_win_record(self) -> None:
        update_record(self.records, self.layout_index, self.moves)
        if self.persist:
            save_records(self.records, self.record_path)
