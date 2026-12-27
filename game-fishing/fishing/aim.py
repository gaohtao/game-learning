"""提前量：求解子弹与匀速游鱼的截击时间和瞄准点。"""

from __future__ import annotations

import math


def intercept_time(
    origin: tuple[float, float],
    target: tuple[float, float],
    velocity: tuple[float, float],
    bullet_speed: float,
) -> float | None:
    """返回最小正截击时间。无解时返回 None。

    设炮口为 C，鱼当前位置为 P，鱼速度为 V，子弹速率为 S。
    子弹飞行 t 秒后到达 P + V t，因此：
        |P + V t - C| = S t
    令 D = P - C，两边平方：
        (V·V - S^2) t^2 + 2 (D·V) t + D·D = 0
    解这个一元二次方程，取最小正根。
    """
    dx = target[0] - origin[0]
    dy = target[1] - origin[1]
    vx, vy = velocity
    a = vx * vx + vy * vy - bullet_speed * bullet_speed
    b = 2 * (dx * vx + dy * vy)
    c = dx * dx + dy * dy
    if abs(a) < 1e-9:
        if abs(b) < 1e-9:
            return None
        t = -c / b
        return t if t > 1e-6 else None
    disc = b * b - 4 * a * c
    if disc < 0:
        return None
    root = math.sqrt(disc)
    candidates = [(-b - root) / (2 * a), (-b + root) / (2 * a)]
    positive = [t for t in candidates if t > 1e-6]
    if not positive:
        return None
    return min(positive)


def aim_point(
    origin: tuple[float, float],
    target: tuple[float, float],
    velocity: tuple[float, float],
    bullet_speed: float,
) -> tuple[float, float] | None:
    time = intercept_time(origin, target, velocity, bullet_speed)
    if time is None:
        return None
    return (target[0] + velocity[0] * time, target[1] + velocity[1] * time)


def direction_to(origin: tuple[float, float], point: tuple[float, float]) -> tuple[float, float]:
    dx = point[0] - origin[0]
    dy = point[1] - origin[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return (0.0, -1.0)
    return (dx / length, dy / length)
