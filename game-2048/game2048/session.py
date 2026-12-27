"""一局游戏：分数、悔棋栈，以及对棋盘操作的封装。"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from game2048 import board as board_mod
from game2048.storage import load_best_score, save_best_score


@dataclass
class Snapshot:
    board: list[list[int]]
    score: int
    won: bool
    continued: bool


class GameSession:
    def __init__(
        self,
        score_path: Path | None = None,
        choice: Callable | None = None,
        random_fn: Callable | None = None,
        persist_best: bool = True,
    ) -> None:
        self.score_path = score_path
        self.choice = choice
        self.random_fn = random_fn
        self.persist_best = persist_best
        self.best_score = load_best_score(score_path)
        self.board = board_mod.empty_board()
        self.score = 0
        self.won = False
        self.continued = False
        self.history: list[Snapshot] = []

    def start(self) -> None:
        self.board = board_mod.empty_board()
        self.score = 0
        self.won = False
        self.continued = False
        self.history = []
        self._spawn()
        self._spawn()

    def can_undo(self) -> bool:
        return bool(self.history)

    def undo(self) -> bool:
        if not self.history:
            return False
        snap = self.history.pop()
        self.board = snap.board
        self.score = snap.score
        self.won = snap.won
        self.continued = snap.continued
        return True

    def move(self, direction: str) -> bool:
        new_board, gained, changed = board_mod.move(self.board, direction)
        if not changed:
            return False
        self.history.append(
            Snapshot(
                board=board_mod.clone_board(self.board),
                score=self.score,
                won=self.won,
                continued=self.continued,
            )
        )
        self.board = new_board
        self.score += gained
        self._spawn()
        if board_mod.has_won(self.board):
            self.won = True
        self._update_best()
        return True

    def continue_after_win(self) -> None:
        self.continued = True

    def has_move(self) -> bool:
        return board_mod.has_move(self.board)

    def needs_win_prompt(self) -> bool:
        return self.won and not self.continued

    def _spawn(self) -> None:
        board_mod.spawn_tile(self.board, choice=self.choice, random_fn=self.random_fn)

    def _update_best(self) -> None:
        if self.score > self.best_score:
            self.best_score = self.score
            if self.persist_best:
                save_best_score(self.best_score, self.score_path)

    def snapshot(self) -> dict:
        return {
            "board": deepcopy(self.board),
            "score": self.score,
            "best_score": self.best_score,
            "won": self.won,
            "continued": self.continued,
            "history_size": len(self.history),
        }
