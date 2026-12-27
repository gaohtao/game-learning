"""一局雷霆战机：关卡推进、模式切换和记录。"""

from __future__ import annotations

from pathlib import Path
from random import Random

from thunder.ai import choose_move
from thunder.levels import LEVEL_COUNT, level_spec
from thunder.storage import load_records, save_records
from thunder.world import Battle, new_battle, tick


class GameSession:
    def __init__(
        self,
        record_path: Path | None = None,
        persist: bool = True,
        rng: Random | None = None,
    ) -> None:
        self.record_path = record_path
        self.persist = persist
        records = load_records(record_path)
        self.best_score = records["best_score"]
        self.best_level = records["best_level"]
        self.rng = rng or Random()
        self.battle = new_battle(1, self.rng)
        self.mode = "1.0"
        self.auto = False
        self.total_score = 0
        self.level_banner = 0

    def start(self, mode: str = "1.0") -> None:
        if mode not in ("1.0", "2.0"):
            raise ValueError(f"未知模式: {mode}")
        self.mode = mode
        self.auto = mode == "2.0"
        self.total_score = 0
        self.level_banner = 90
        self.battle = new_battle(1, self.rng)

    def toggle_auto(self) -> None:
        self.auto = not self.auto
        self.mode = "2.0" if self.auto else "1.0"

    def tick(self, dx: float = 0.0, dy: float = 0.0, bomb: bool = False) -> None:
        if self.level_banner > 0:
            self.level_banner -= 1
        if self.battle.cleared:
            self._advance_level()
            return
        if self.battle.failed:
            return
        if self.auto:
            dx, dy, bomb = choose_move(self.battle)
        tick(self.battle, dx, dy, bomb)
        self.total_score = self._score_so_far()
        self._remember()

    def _score_so_far(self) -> int:
        return self.total_score if self.battle.failed else self.battle.score + self._cleared_bonus()

    def _cleared_bonus(self) -> int:
        return 0

    def _advance_level(self) -> None:
        gained = self.battle.score
        self.total_score = gained
        if self.battle.level >= LEVEL_COUNT:
            self.battle.cleared = True
            self._remember(won=True)
            return
        carry = self.battle.player
        next_level = self.battle.level + 1
        self.battle = new_battle(next_level, self.rng, carry)
        self.battle.score = gained
        self.total_score = gained
        self.level_banner = 90
        self._remember()

    def _remember(self, won: bool = False) -> None:
        level = LEVEL_COUNT if won else self.battle.level
        changed = False
        if self.total_score > self.best_score:
            self.best_score = self.total_score
            changed = True
        if level > self.best_level:
            self.best_level = level
            changed = True
        if changed and self.persist:
            save_records(self.best_score, self.best_level, self.record_path)

    def level_name(self) -> str:
        return str(level_spec(self.battle.level)["name"])

    def won(self) -> bool:
        return self.battle.level >= LEVEL_COUNT and self.battle.cleared and not self.battle.failed
