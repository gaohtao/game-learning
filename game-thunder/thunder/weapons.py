"""玩家武器等级与弹幕形状。"""

from __future__ import annotations

MAX_WEAPON = 4
FIRE_COOLDOWN = (12, 10, 8, 7)


def fire_cooldown(level: int) -> int:
    index = min(MAX_WEAPON, max(1, level)) - 1
    return FIRE_COOLDOWN[index]


def player_shot_specs(cx: float, y: float, level: int) -> list[tuple[float, float, float, float, int]]:
    """返回 (x, y, vx, vy, damage)。等级越高，弹道越多。"""
    level = min(MAX_WEAPON, max(1, level))
    if level == 1:
        return [(cx, y, 0.0, -10.0, 1)]
    if level == 2:
        return [(cx - 8, y, 0.0, -10.0, 1), (cx + 8, y, 0.0, -10.0, 1)]
    if level == 3:
        return [
            (cx, y, 0.0, -11.0, 1),
            (cx - 10, y, -2.2, -10.0, 1),
            (cx + 10, y, 2.2, -10.0, 1),
        ]
    return [
        (cx, y, 0.0, -12.0, 2),
        (cx - 8, y, -1.4, -11.0, 1),
        (cx + 8, y, 1.4, -11.0, 1),
        (cx - 16, y, -3.0, -9.5, 1),
        (cx + 16, y, 3.0, -9.5, 1),
    ]
