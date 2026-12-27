"""自动作战：躲避子弹、对齐敌机、拾取道具。"""

from __future__ import annotations

from thunder.world import HEIGHT, WIDTH, Battle


def choose_move(battle: Battle) -> tuple[float, float, bool]:
    player = battle.player
    px, py = player.center()
    danger = _danger_xs(battle, py)
    target_x = _desired_x(battle, px)
    safe_x = _nearest_safe_x(target_x, danger, player.w)
    dx = 0.0
    if safe_x < px - 4:
        dx = -3.4
    elif safe_x > px + 4:
        dx = 3.4
    dy = 0.0
    if py < HEIGHT - 90:
        dy = 1.6
    elif py > HEIGHT - 70:
        dy = -1.2
    bomb = _should_bomb(battle, danger)
    return dx, dy, bomb


def _desired_x(battle: Battle, px: float) -> float:
    items = [item for item in battle.items if item.alive]
    if items:
        nearest = min(items, key=lambda item: abs(item.x + item.w / 2 - px) + abs(item.y - battle.player.y))
        if nearest.y > battle.player.y - 180:
            return nearest.x + nearest.w / 2
    if battle.boss and battle.boss.alive:
        return battle.boss.x + battle.boss.w / 2
    live = [enemy for enemy in battle.enemies if enemy.alive]
    if live:
        nearest = min(live, key=lambda enemy: abs(enemy.x + enemy.w / 2 - px) + enemy.y)
        return nearest.x + nearest.w / 2
    return WIDTH / 2


def _danger_xs(battle: Battle, py: float) -> list[tuple[float, float]]:
    zones: list[tuple[float, float]] = []
    for bullet in battle.bullets:
        if bullet.friendly or not bullet.alive:
            continue
        if bullet.y > py + 20:
            continue
        frames = max(1.0, (py - bullet.y) / max(0.8, bullet.vy))
        future_x = bullet.x + bullet.vx * frames
        zones.append((future_x - 22, future_x + 22))
    for enemy in battle.enemies:
        if enemy.alive and enemy.y + enemy.h > battle.player.y - 50:
            zones.append((enemy.x - 10, enemy.x + enemy.w + 10))
    return zones


def _nearest_safe_x(target: float, danger: list[tuple[float, float]], width: float) -> float:
    candidate = min(WIDTH - width / 2, max(width / 2, target))
    if not _blocked(candidate, danger):
        return candidate
    best = candidate
    best_dist = 10**9
    for step in range(1, 18):
        for direction in (-1, 1):
            x = candidate + direction * step * 12
            if x < width / 2 or x > WIDTH - width / 2:
                continue
            if not _blocked(x, danger) and abs(x - target) < best_dist:
                best = x
                best_dist = abs(x - target)
                return best
    return WIDTH / 2 if _blocked(candidate, danger) else candidate


def _blocked(x: float, danger: list[tuple[float, float]]) -> bool:
    return any(left <= x <= right for left, right in danger)


def _should_bomb(battle: Battle, danger: list[tuple[float, float]]) -> bool:
    if battle.player.bombs <= 0:
        return False
    px, _ = battle.player.center()
    crowded = sum(1 for bullet in battle.bullets if not bullet.friendly and bullet.alive)
    if crowded >= 10 and _blocked(px, danger):
        return True
    if battle.boss and battle.boss.alive and battle.boss.hp <= 18 and crowded >= 6:
        return True
    return False
