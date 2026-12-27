"""一局坦克大战：关卡推进、胜负、模式和记录。"""

from __future__ import annotations

from pathlib import Path
from random import Random

from tank.ai import auto_run, enemy_act, seek_target, spawn_enemy
from tank.levels import LEVEL_COUNT, level_name, parse_level
from tank.storage import load_records, save_records
from tank.world import fire, living_enemies, tick_cooldowns, try_move, update_bullets

MODES = ("1.0", "2.0", "3.0")
MODE_LABELS = {"1.0": "1.0 手动", "2.0": "2.0 自动运行", "3.0": "3.0 A* 寻敌"}


class GameSession:
    def __init__(
        self,
        record_path: Path | None = None,
        persist: bool = True,
        rng: Random | None = None,
    ) -> None:
        self.record_path = record_path
        self.persist = persist
        self.records = load_records(record_path)
        self.rng = rng or Random()
        self.level_index = 1
        self.mode = "1.0"
        self.world = parse_level(1)
        self.score = 0
        self.lives = 3
        self.won = False
        self.lost = False
        self.level_cleared = False

    def start(self, level_index: int = 1, mode: str = "1.0") -> None:
        if mode not in MODES:
            raise ValueError(f"未知模式: {mode}")
        self.level_index = level_index
        self.mode = mode
        self.world = parse_level(level_index)
        self.score = 0
        self.lives = 3
        self.won = False
        self.lost = False
        self.level_cleared = False
        spawn_enemy(self.world)
        spawn_enemy(self.world)

    def current_name(self) -> str:
        return level_name(self.level_index)

    def tick(self, move_dir: str | None = None, shooting: bool = False) -> None:
        if self.won or self.lost or self.level_cleared:
            return
        world = self.world
        tick_cooldowns(world)
        if self.mode == "1.0":
            if move_dir:
                try_move(world, world.player, move_dir)
            if shooting:
                fire(world, world.player)
        elif self.mode == "2.0":
            auto_run(world, self.rng)
        else:
            seek_target(world)
        for enemy in list(world.enemies):
            enemy_act(world, enemy, self.rng)
        update_bullets(world)
        killed = sum(1 for enemy in world.enemies if not enemy.alive)
        if killed:
            self.score += killed * 100
            world.enemies = living_enemies(world)
        world.spawn_timer += 1
        if world.spawn_timer >= 40:
            world.spawn_timer = 0
            spawn_enemy(world)
        if not world.player.alive:
            self.lives -= 1
            if self.lives <= 0:
                self.lost = True
                self._save()
                return
            self._respawn_player()
        if not world.base_alive:
            self.lost = True
            self._save()
            return
        if world.remaining_enemies <= 0 and not living_enemies(world):
            self.level_cleared = True
            self.score += 300
            if self.level_index >= LEVEL_COUNT:
                self.won = True
            self._save()

    def next_level(self) -> bool:
        if self.level_index >= LEVEL_COUNT:
            return False
        mode = self.mode
        score = self.score
        lives = self.lives
        self.start(self.level_index + 1, mode)
        self.score = score
        self.lives = lives
        return True

    def _respawn_player(self) -> None:
        fresh = parse_level(self.level_index)
        self.world.player = fresh.player
        self.world.player.hp = 3

    def _save(self) -> None:
        self.records["best_score"] = max(self.records.get("best_score", 0), self.score)
        reached = self.level_index if self.level_cleared or self.won else max(0, self.level_index - 1)
        self.records["best_level"] = max(self.records.get("best_level", 0), reached)
        if self.persist:
            save_records(self.records, self.record_path)
