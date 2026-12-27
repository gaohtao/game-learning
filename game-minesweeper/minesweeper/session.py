"""一局扫雷：计时、分数、胜负和记录刷新。"""

from __future__ import annotations

import random
import time
from pathlib import Path
from typing import Any, Callable

from minesweeper.board import (
    DIFFICULTY_FACTOR,
    SIZE_FACTOR,
    Board,
    board_shape,
    mine_count_for,
)
from minesweeper.storage import get_record, load_records, save_records, update_record


class GameSession:
    def __init__(
        self,
        record_path: Path | None = None,
        clock: Callable[[], float] | None = None,
        sample: Callable | None = None,
        rng: random.Random | None = None,
        persist: bool = True,
    ) -> None:
        self.record_path = record_path
        self.clock = clock or time.monotonic
        self.sample = sample
        self.rng = rng
        self.persist = persist
        self.records = load_records(record_path)
        self.size = "small"
        self.difficulty = "low"
        self.board = Board(9, 9, 10)
        self.score = 0
        self.started = False
        self._elapsed = 0.0
        self._running_since: float | None = None
        self.paused = False

    def start(self, size: str = "small", difficulty: str = "low") -> None:
        rows, cols = board_shape(size)
        mines = mine_count_for(size, difficulty)
        self.size = size
        self.difficulty = difficulty
        self.board = Board(rows, cols, mines)
        self.score = 0
        self.started = False
        self._elapsed = 0.0
        self._running_since = None
        self.paused = False

    def current_record(self) -> dict[str, Any]:
        return get_record(self.records, self.size, self.difficulty)

    def elapsed(self) -> float:
        extra = 0.0
        if self._running_since is not None:
            extra = self.clock() - self._running_since
        return self._elapsed + extra

    def pause_clock(self) -> None:
        if self._running_since is None:
            self.paused = True
            return
        self._elapsed += self.clock() - self._running_since
        self._running_since = None
        self.paused = True

    def resume_clock(self) -> None:
        self.paused = False
        if self.started and not self.board.won and not self.board.lost and self._running_since is None:
            self._running_since = self.clock()

    def reveal(self, row: int, col: int) -> bool:
        if self.paused or self.board.won or self.board.lost:
            return False
        if not self.board.planted:
            self.board.plant_mines(row, col, sample=self.sample, rng=self.rng)
        opened = self.board.reveal(row, col)
        return self._after_action(opened)

    def toggle_flag(self, row: int, col: int) -> bool:
        if self.paused or self.board.won or self.board.lost:
            return False
        return self.board.toggle_flag(row, col)

    def chord(self, row: int, col: int) -> bool:
        if self.paused or self.board.won or self.board.lost:
            return False
        opened = self.board.chord(row, col)
        if not opened and not self.board.lost:
            return False
        return self._after_action(opened)

    def visible_view(self) -> dict[str, Any]:
        return {
            "rows": self.board.rows,
            "cols": self.board.cols,
            "mine_count": self.board.mine_count,
            "revealed": [row[:] for row in self.board.revealed],
            "flagged": [row[:] for row in self.board.flagged],
            "counts": self.board.visible_counts(),
            "started": self.board.planted,
            "won": self.board.won,
            "lost": self.board.lost,
        }

    def _after_action(self, opened: list[tuple[int, int]]) -> bool:
        if opened or self.board.lost:
            if not self.started:
                self.started = True
                if not self.paused:
                    self._running_since = self.clock()
        if opened:
            self.score += 10 * len(opened)
        if self.board.lost or self.board.won:
            self._freeze_clock()
        if self.board.won:
            self.score += self._win_bonus()
            self._save_win_record()
        return bool(opened) or self.board.lost

    def _win_bonus(self) -> int:
        difficulty_factor = DIFFICULTY_FACTOR[self.difficulty]
        size_factor = SIZE_FACTOR[self.size]
        time_bonus = max(0, 600 - int(self.elapsed())) * difficulty_factor
        return self.board.mine_count * 20 * difficulty_factor * size_factor + time_bonus

    def _save_win_record(self) -> None:
        update_record(self.records, self.size, self.difficulty, self.score, self.elapsed())
        if self.persist:
            save_records(self.records, self.record_path)

    def _freeze_clock(self) -> None:
        if self._running_since is not None:
            self._elapsed += self.clock() - self._running_since
            self._running_since = None
