"""一局捕鱼：分数、模式和最高分。"""

from __future__ import annotations

from pathlib import Path
from random import Random

from fishing.aim import aim_point, direction_to
from fishing.storage import load_best_score, save_best_score
from fishing.world import BULLET_SPEED, CANNON, Ocean, best_target, fire, spawn_fish, tick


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
        self.ocean = Ocean(rng=self.rng)
        self.score = 0
        self.mode = "1.0"
        self.cooldown = 0
        self.last_aim: tuple[float, float] | None = None

    def start(self, mode: str = "1.0") -> None:
        if mode not in ("1.0", "2.0"):
            raise ValueError(f"未知模式: {mode}")
        self.mode = mode
        self.ocean = Ocean(rng=self.rng)
        self.score = 0
        self.cooldown = 0
        self.last_aim = None
        for _ in range(6):
            spawn_fish(self.ocean)

    def shoot_at(self, point: tuple[float, float]) -> bool:
        if self.cooldown > 0:
            return False
        fire(self.ocean, direction_to(CANNON, point))
        self.cooldown = 10
        return True

    def tick(self, manual_target: tuple[float, float] | None = None, shooting: bool = False) -> None:
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.mode == "1.0":
            if shooting and manual_target is not None:
                self.shoot_at(manual_target)
        else:
            self._auto_fire()
        gained = tick(self.ocean)
        if gained:
            self.score += gained
            if self.score > self.best_score:
                self.best_score = self.score
                if self.persist:
                    save_best_score(self.best_score, self.score_path)

    def _auto_fire(self) -> None:
        target = best_target(self.ocean)
        if target is None:
            self.last_aim = None
            return
        point = aim_point(CANNON, (target.x, target.y), (target.vx, target.vy), BULLET_SPEED)
        self.last_aim = point
        if point is not None:
            self.shoot_at(point)
