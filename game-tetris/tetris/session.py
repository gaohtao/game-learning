"""一局俄罗斯方块：当前方块、消行、计分、速度和最高分。"""

from __future__ import annotations

from pathlib import Path
from random import Random

from tetris.ai import choose_placement
from tetris.board import (
    clear_rows,
    drop_row,
    empty_board,
    fits,
    full_rows,
    lock_piece,
    spawn_col,
    try_rotate,
)
from tetris.pieces import CLASSIC, BagRandomizer, piece_ids
from tetris.storage import load_best_scores, save_best_scores

SPEED_LEVELS = (1, 2, 3, 4, 5)
SPEED_MS = {1: 800, 2: 620, 3: 460, 4: 320, 5: 200}
LINE_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}
CLEAR_MS = 360


class GameSession:
    def __init__(
        self,
        score_path: Path | None = None,
        persist: bool = True,
        rng: Random | None = None,
    ) -> None:
        self.score_path = score_path
        self.persist = persist
        self.best_scores = load_best_scores(score_path)
        self.rng = rng or Random()
        self.mode = CLASSIC
        self.speed = 1
        self.board = empty_board()
        self.bag = BagRandomizer(self.mode, self.rng)
        self.current_id = ""
        self.rotation = 0
        self.row = 0
        self.col = 0
        self.next_id = ""
        self.hold_id = ""
        self.hold_used = False
        self.score = 0
        self.lines = 0
        self.game_over = False
        self.clearing_rows: list[int] = []
        self.clear_elapsed = 0
        self.ai_plan: list[str] = []

    def start(self, mode: str = CLASSIC, speed: int = 1) -> None:
        if speed not in SPEED_LEVELS:
            raise ValueError(f"速度档超出范围: {speed}")
        piece_ids(mode)
        self.mode = mode
        self.speed = speed
        self.board = empty_board()
        self.bag = BagRandomizer(mode, self.rng)
        self.hold_id = ""
        self.hold_used = False
        self.score = 0
        self.lines = 0
        self.game_over = False
        self.clearing_rows = []
        self.clear_elapsed = 0
        self.ai_plan = []
        self.next_id = self.bag.next_id()
        self._spawn()

    def best_score(self) -> int:
        return int(self.best_scores.get(self.mode, 0))

    def fall_interval(self) -> int:
        return SPEED_MS[self.speed]

    def busy_clearing(self) -> bool:
        return bool(self.clearing_rows)

    def move(self, d_col: int) -> bool:
        if not self._can_act():
            return False
        if fits(self.board, self.current_id, self.rotation, self.row, self.col + d_col):
            self.col += d_col
            return True
        return False

    def rotate(self, delta: int = 1) -> bool:
        if not self._can_act():
            return False
        result = try_rotate(self.board, self.current_id, self.rotation, self.row, self.col, delta)
        if result is None:
            return False
        self.rotation, self.row, self.col = result
        return True

    def soft_drop(self) -> bool:
        if not self._can_act():
            return False
        if fits(self.board, self.current_id, self.rotation, self.row + 1, self.col):
            self.row += 1
            self.score += 1
            return True
        self._lock_current()
        return True

    def hard_drop(self) -> bool:
        if not self._can_act():
            return False
        target = drop_row(self.board, self.current_id, self.rotation, self.row, self.col)
        self.score += max(0, target - self.row) * 2
        self.row = target
        self._lock_current()
        return True

    def hold(self) -> bool:
        if not self._can_act() or self.hold_used:
            return False
        current = self.current_id
        if self.hold_id:
            self.current_id = self.hold_id
            self.hold_id = current
            self._reset_pose()
            if not fits(self.board, self.current_id, self.rotation, self.row, self.col):
                self.game_over = True
        else:
            self.hold_id = current
            self._spawn()
        self.hold_used = True
        self.ai_plan = []
        return True

    def tick_gravity(self) -> bool:
        if not self._can_act():
            return False
        if fits(self.board, self.current_id, self.rotation, self.row + 1, self.col):
            self.row += 1
            return True
        self._lock_current()
        return True

    def tick_clear(self, elapsed_ms: int) -> bool:
        if not self.clearing_rows:
            return False
        self.clear_elapsed += elapsed_ms
        if self.clear_elapsed >= CLEAR_MS:
            self.finish_clear()
            return True
        return False

    def finish_clear(self) -> None:
        if not self.clearing_rows:
            return
        self.board, cleared = clear_rows(self.board, self.clearing_rows)
        self.lines += cleared
        self.score += LINE_SCORES.get(cleared, cleared * 200) * self.speed
        self.clearing_rows = []
        self.clear_elapsed = 0
        self._spawn()
        self._update_best()

    def ghost_row(self) -> int:
        return drop_row(self.board, self.current_id, self.rotation, self.row, self.col)

    def prepare_ai(self) -> None:
        self.ai_plan = []

    def step_ai(self) -> bool:
        if not self._can_act():
            return False
        placement = choose_placement(self.board, self.current_id)
        if placement is None:
            return self.hard_drop()
        target_rotation, target_col = placement
        current_rotation = self.rotation % len_rotations(self.current_id)
        if current_rotation != target_rotation % len_rotations(self.current_id):
            if self.rotate(1):
                return True
        if self.col < target_col:
            if self.move(1):
                return True
        elif self.col > target_col:
            if self.move(-1):
                return True
        return self.hard_drop()

    def _can_act(self) -> bool:
        return not self.game_over and not self.clearing_rows and bool(self.current_id)

    def _spawn(self) -> None:
        self.current_id = self.next_id
        self.next_id = self.bag.next_id()
        self.hold_used = False
        self.ai_plan = []
        self._reset_pose()
        if not fits(self.board, self.current_id, self.rotation, self.row, self.col):
            self.game_over = True
            self._update_best()

    def _reset_pose(self) -> None:
        self.rotation = 0
        self.row = 0
        self.col = spawn_col(self.current_id, 0)

    def _lock_current(self) -> None:
        self.board = lock_piece(self.board, self.current_id, self.rotation, self.row, self.col)
        rows = full_rows(self.board)
        self.current_id = ""
        self.ai_plan = []
        if rows:
            self.clearing_rows = rows
            self.clear_elapsed = 0
            return
        self._spawn()
        self._update_best()

    def _update_best(self) -> None:
        if self.score > self.best_score():
            self.best_scores[self.mode] = self.score
            if self.persist:
                save_best_scores(self.best_scores, self.score_path)


def len_rotations(piece_id: str) -> int:
    from tetris.pieces import ROTATIONS

    return len(ROTATIONS[piece_id])
