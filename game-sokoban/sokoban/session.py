"""一局推箱子：关卡进度、步数、悔棋栈和通关记录。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sokoban.board import LevelMap, is_won, try_move
from sokoban.levels import LEVEL_COUNT, LEVELS
from sokoban.storage import load_records, save_records, update_record


@dataclass
class Snapshot:
    player: tuple[int, int]
    boxes: frozenset[tuple[int, int]]
    moves: int
    pushes: int


class GameSession:
    def __init__(
        self,
        record_path: Path | None = None,
        persist: bool = True,
    ) -> None:
        self.record_path = record_path
        self.persist = persist
        self.records = load_records(record_path)
        self.level_index = 1
        self.level = LEVELS[0]
        self.player = self.level.player
        self.boxes = self.level.boxes
        self.moves = 0
        self.pushes = 0
        self.history: list[Snapshot] = []
        self.won = False

    def start(self, level_index: int = 1) -> None:
        if not 1 <= level_index <= LEVEL_COUNT:
            raise ValueError(f"关卡编号超出范围: {level_index}")
        self.level_index = level_index
        self.level = LEVELS[level_index - 1]
        self.player = self.level.player
        self.boxes = self.level.boxes
        self.moves = 0
        self.pushes = 0
        self.history = []
        self.won = False

    def current_record(self) -> dict[str, Any]:
        return dict(self.records.get(str(self.level_index), {}))

    def can_undo(self) -> bool:
        return bool(self.history)

    def undo(self) -> bool:
        if not self.history or self.won:
            return False
        snap = self.history.pop()
        self.player = snap.player
        self.boxes = snap.boxes
        self.moves = snap.moves
        self.pushes = snap.pushes
        return True

    def move(self, direction: str) -> bool:
        if self.won:
            return False
        result = try_move(self.level, self.player, self.boxes, direction)
        if result is None:
            return False
        self.history.append(
            Snapshot(
                player=self.player,
                boxes=self.boxes,
                moves=self.moves,
                pushes=self.pushes,
            )
        )
        self.player, self.boxes, pushed = result
        self.moves += 1
        if pushed:
            self.pushes += 1
        if is_won(self.level, self.boxes):
            self.won = True
            self._save_win_record()
        return True

    def has_next_level(self) -> bool:
        return self.level_index < LEVEL_COUNT

    def cleared_count(self) -> int:
        return sum(1 for item in self.records.values() if item.get("cleared"))

    def _save_win_record(self) -> None:
        update_record(self.records, self.level_index, self.moves, self.pushes)
        if self.persist:
            save_records(self.records, self.record_path)
