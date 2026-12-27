"""一局贪吃蛇：步进节奏、模式和最高分。"""

from __future__ import annotations

from pathlib import Path
from random import Random

from snake.ai import choose_direction
from snake.board import SnakeGame, new_game, step, turn
from snake.storage import load_best_score, save_best_score


class GameSession:
    def __init__(
        self,
        score_path: Path | None = None,
        persist: bool = True,
        rng: Random | None = None,
    ) -> None:
        self.score_path = score_path
        self.persist = persist
        self.best_score = load_best_score(score_path)
        self.rng = rng or Random()
        self.game = new_game(self.rng)
        self.mode = "1.0"
        self.frames = 0

    def start(self, mode: str = "1.0") -> None:
        if mode not in ("1.0", "2.0"):
            raise ValueError(f"未知模式: {mode}")
        self.mode = mode
        self.game = new_game(self.rng)
        self.frames = 0

    def turn(self, direction: str) -> None:
        if self.mode == "1.0":
            turn(self.game, direction)

    def tick(self) -> None:
        if not self.game.alive:
            return
        self.frames += 1
        interval = max(4, 10 - self.game.score // 40)
        if self.frames < interval:
            return
        self.frames = 0
        if self.mode == "2.0":
            turn(self.game, choose_direction(self.game))
        step(self.game)
        if self.game.score > self.best_score:
            self.best_score = self.game.score
            if self.persist:
                save_best_score(self.best_score, self.score_path)

    def step_once(self) -> None:
        if self.mode == "2.0":
            turn(self.game, choose_direction(self.game))
        step(self.game)
