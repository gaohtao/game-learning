"""敌军、2.0 自动运行和 3.0 A* 寻敌。"""

from __future__ import annotations

from random import Random

from tank.pathfinding import next_direction
from tank.world import DIR_ORDER, TILE, Tank, World, fire, living_enemies, try_move


def aligned(a: Tank, b: Tank) -> str | None:
    ax, ay = a.center
    bx, by = b.center
    if abs(ax - bx) < 10:
        return "down" if by > ay else "up"
    if abs(ay - by) < 10:
        return "right" if bx > ax else "left"
    return None


def enemy_act(world: World, enemy: Tank, rng: Random) -> None:
    if not enemy.alive:
        return
    target = world.player if world.player.alive else None
    direction = aligned(enemy, target) if target else None
    if direction:
        enemy.direction = direction
        fire(world, enemy)
        return
    if rng.random() < 0.04:
        enemy.direction = rng.choice(DIR_ORDER)
    if not try_move(world, enemy, enemy.direction, speed=1.4):
        enemy.direction = rng.choice(DIR_ORDER)
    if rng.random() < 0.03:
        fire(world, enemy)


def auto_run(world: World, rng: Random) -> None:
    """2.0：自动移动并射击，但不做全局寻路。"""
    player = world.player
    enemies = living_enemies(world)
    if not player.alive or not enemies:
        return
    target = min(enemies, key=lambda enemy: _dist(player, enemy))
    direction = aligned(player, target)
    if direction:
        player.direction = direction
        fire(world, player)
        return
    px, py = player.center
    tx, ty = target.center
    prefer = "right" if tx > px else "left"
    if abs(ty - py) > abs(tx - px):
        prefer = "down" if ty > py else "up"
    if not try_move(world, player, prefer, speed=2.0):
        try_move(world, player, rng.choice(DIR_ORDER), speed=2.0)
    if rng.random() < 0.08:
        fire(world, player)


def seek_target(world: World) -> None:
    """3.0：用 A* 走向最近敌军，对齐后开火。"""
    player = world.player
    enemies = living_enemies(world)
    if not player.alive or not enemies:
        return
    target = min(enemies, key=lambda enemy: _dist(player, enemy))
    direction = aligned(player, target)
    if direction:
        player.direction = direction
        fire(world, player)
        return
    step = next_direction(world, player.tile(), target.tile())
    if step:
        try_move(world, player, step, speed=2.0)
    fire(world, player)


def _dist(a: Tank, b: Tank) -> float:
    ax, ay = a.center
    bx, by = b.center
    return abs(ax - bx) + abs(ay - by)


def spawn_enemy(world: World) -> bool:
    if world.remaining_enemies <= 0 or not world.spawn_points:
        return False
    if len(living_enemies(world)) >= 3:
        return False
    col, row = world.spawn_points[world.remaining_enemies % len(world.spawn_points)]
    enemy = Tank(col * TILE + 2, row * TILE + 2, "down", "enemy", hp=1)
    world.enemies.append(enemy)
    world.remaining_enemies -= 1
    return True
