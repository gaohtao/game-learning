"""地图格子、坦克、子弹和碰撞。"""

from __future__ import annotations

from dataclasses import dataclass, field

TILE = 32
DIRS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
DIR_ORDER = ("up", "right", "down", "left")

EMPTY = "."
BRICK = "#"
STEEL = "@"
WATER = "~"
GRASS = "*"
BASE = "B"
PLAYER_SPAWN = "P"
ENEMY_SPAWN = "E"

BLOCK_TANK = {BRICK, STEEL, WATER, BASE}
BLOCK_BULLET = {BRICK, STEEL, BASE}


@dataclass
class Tank:
    x: float
    y: float
    direction: str
    team: str
    alive: bool = True
    cooldown: int = 0
    hp: int = 1

    @property
    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, TILE - 4, TILE - 4)

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + (TILE - 4) / 2, self.y + (TILE - 4) / 2)

    def tile(self) -> tuple[int, int]:
        cx, cy = self.center
        return int(cx // TILE), int(cy // TILE)


@dataclass
class Bullet:
    x: float
    y: float
    direction: str
    team: str
    alive: bool = True
    speed: float = 6.0

    @property
    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, 8, 8)


@dataclass
class World:
    tiles: list[list[str]]
    player: Tank
    enemies: list[Tank] = field(default_factory=list)
    bullets: list[Bullet] = field(default_factory=list)
    spawn_points: list[tuple[int, int]] = field(default_factory=list)
    base_alive: bool = True
    remaining_enemies: int = 0
    spawn_timer: int = 0

    @property
    def rows(self) -> int:
        return len(self.tiles)

    @property
    def cols(self) -> int:
        return len(self.tiles[0])

    def in_bounds(self, col: int, row: int) -> bool:
        return 0 <= col < self.cols and 0 <= row < self.rows

    def tile_at(self, col: int, row: int) -> str:
        if not self.in_bounds(col, row):
            return STEEL
        return self.tiles[row][col]


def clone_tiles(tiles: list[list[str]]) -> list[list[str]]:
    return [row[:] for row in tiles]


def rects_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


def tiles_under_rect(rect: tuple[float, float, float, float]) -> list[tuple[int, int]]:
    x, y, w, h = rect
    left = int(x // TILE)
    right = int((x + w - 1) // TILE)
    top = int(y // TILE)
    bottom = int((y + h - 1) // TILE)
    cells = []
    for row in range(top, bottom + 1):
        for col in range(left, right + 1):
            cells.append((col, row))
    return cells


def tank_blocked(world: World, tank: Tank, x: float, y: float) -> bool:
    probe = Tank(x, y, tank.direction, tank.team)
    width = world.cols * TILE
    height = world.rows * TILE
    if x < 0 or y < 0 or x + TILE - 4 > width or y + TILE - 4 > height:
        return True
    for col, row in tiles_under_rect(probe.rect):
        if world.tile_at(col, row) in BLOCK_TANK:
            return True
    others = [world.player, *world.enemies]
    for other in others:
        if other is tank or not other.alive:
            continue
        if rects_overlap(probe.rect, other.rect):
            return True
    return False


def try_move(world: World, tank: Tank, direction: str, speed: float = 2.0) -> bool:
    if not tank.alive:
        return False
    tank.direction = direction
    dx, dy = DIRS[direction]
    nx = tank.x + dx * speed
    ny = tank.y + dy * speed
    if tank_blocked(world, tank, nx, ny):
        return False
    tank.x = nx
    tank.y = ny
    return True


def fire(world: World, tank: Tank) -> Bullet | None:
    if not tank.alive or tank.cooldown > 0:
        return None
    dx, dy = DIRS[tank.direction]
    cx, cy = tank.center
    bullet = Bullet(cx - 4 + dx * 12, cy - 4 + dy * 12, tank.direction, tank.team)
    world.bullets.append(bullet)
    tank.cooldown = 18
    return bullet


def bullet_tile_hit(world: World, bullet: Bullet) -> str | None:
    for col, row in tiles_under_rect(bullet.rect):
        tile = world.tile_at(col, row)
        if tile in BLOCK_BULLET:
            if tile == BRICK and world.in_bounds(col, row):
                world.tiles[row][col] = EMPTY
            if tile == BASE:
                world.base_alive = False
                if world.in_bounds(col, row):
                    world.tiles[row][col] = EMPTY
            return tile
    return None


def update_bullets(world: World) -> None:
    for bullet in world.bullets:
        if not bullet.alive:
            continue
        dx, dy = DIRS[bullet.direction]
        bullet.x += dx * bullet.speed
        bullet.y += dy * bullet.speed
        width = world.cols * TILE
        height = world.rows * TILE
        if bullet.x < 0 or bullet.y < 0 or bullet.x > width or bullet.y > height:
            bullet.alive = False
            continue
        if bullet_tile_hit(world, bullet):
            bullet.alive = False
            continue
        targets = [world.player, *world.enemies]
        for tank in targets:
            if not tank.alive or tank.team == bullet.team:
                continue
            if rects_overlap(bullet.rect, tank.rect):
                tank.hp -= 1
                if tank.hp <= 0:
                    tank.alive = False
                bullet.alive = False
                break
    # 子弹对撞
    live = [bullet for bullet in world.bullets if bullet.alive]
    for i, first in enumerate(live):
        for second in live[i + 1 :]:
            if first.team != second.team and rects_overlap(first.rect, second.rect):
                first.alive = False
                second.alive = False
    world.bullets = [bullet for bullet in world.bullets if bullet.alive]


def tick_cooldowns(world: World) -> None:
    for tank in [world.player, *world.enemies]:
        if tank.cooldown > 0:
            tank.cooldown -= 1


def walkable(world: World, col: int, row: int) -> bool:
    return world.tile_at(col, row) not in BLOCK_TANK


def living_enemies(world: World) -> list[Tank]:
    return [enemy for enemy in world.enemies if enemy.alive]
