"""鱼群、炮弹和命中。"""

from __future__ import annotations

from dataclasses import dataclass, field
from random import Random

WIDTH = 640
HEIGHT = 420
CANNON = (WIDTH / 2, HEIGHT - 28)
BULLET_SPEED = 9.0

FISH_TYPES = (
    ("小黄鱼", 16, 1.6, 10, (240, 210, 80)),
    ("热带鱼", 20, 1.3, 20, (80, 200, 220)),
    ("河豚", 26, 0.9, 40, (220, 140, 90)),
    ("鲨鱼", 34, 1.8, 80, (150, 160, 180)),
)


@dataclass
class Fish:
    x: float
    y: float
    vx: float
    vy: float
    radius: float
    score: int
    name: str
    color: tuple[int, int, int]
    alive: bool = True


@dataclass
class Bullet:
    x: float
    y: float
    vx: float
    vy: float
    alive: bool = True


@dataclass
class Ocean:
    fish: list[Fish] = field(default_factory=list)
    bullets: list[Bullet] = field(default_factory=list)
    spawn_timer: int = 0
    rng: Random = field(default_factory=Random)


def spawn_fish(ocean: Ocean) -> Fish:
    name, radius, speed, score, color = ocean.rng.choice(FISH_TYPES)
    left = ocean.rng.random() < 0.5
    y = ocean.rng.uniform(40, HEIGHT - 90)
    vx = speed if left else -speed
    vy = ocean.rng.uniform(-0.3, 0.3)
    x = -radius if left else WIDTH + radius
    fish = Fish(x, y, vx, vy, radius, score, name, color)
    ocean.fish.append(fish)
    return fish


def fire(ocean: Ocean, direction: tuple[float, float]) -> Bullet:
    bullet = Bullet(
        CANNON[0],
        CANNON[1],
        direction[0] * BULLET_SPEED,
        direction[1] * BULLET_SPEED,
    )
    ocean.bullets.append(bullet)
    return bullet


def hit_fish(bullet: Bullet, fish: Fish) -> bool:
    dx = bullet.x - fish.x
    dy = bullet.y - fish.y
    return dx * dx + dy * dy <= (fish.radius + 6) ** 2


def tick(ocean: Ocean) -> int:
    gained = 0
    ocean.spawn_timer += 1
    if ocean.spawn_timer >= 28:
        ocean.spawn_timer = 0
        spawn_fish(ocean)
    for fish in ocean.fish:
        if not fish.alive:
            continue
        fish.x += fish.vx
        fish.y += fish.vy
        if fish.y < 24 or fish.y > HEIGHT - 70:
            fish.vy *= -1
        if fish.x < -60 or fish.x > WIDTH + 60:
            fish.alive = False
    for bullet in ocean.bullets:
        if not bullet.alive:
            continue
        bullet.x += bullet.vx
        bullet.y += bullet.vy
        if bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
            bullet.alive = False
            continue
        for fish in ocean.fish:
            if fish.alive and hit_fish(bullet, fish):
                fish.alive = False
                bullet.alive = False
                gained += fish.score
                break
    ocean.fish = [fish for fish in ocean.fish if fish.alive]
    ocean.bullets = [bullet for bullet in ocean.bullets if bullet.alive]
    return gained


def best_target(ocean: Ocean) -> Fish | None:
    live = [fish for fish in ocean.fish if fish.alive]
    if not live:
        return None
    return max(live, key=lambda fish: fish.score / max(1.0, abs(fish.x - CANNON[0]) + abs(fish.y - CANNON[1])))
