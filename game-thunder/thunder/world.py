"""滚动战场：飞机、子弹、道具、Boss 和碰撞。"""

from __future__ import annotations

from dataclasses import dataclass, field
from random import Random

from thunder.levels import level_spec
from thunder.weapons import MAX_WEAPON, fire_cooldown, player_shot_specs

WIDTH = 480
HEIGHT = 640
PLAYER_W = 36
PLAYER_H = 40


def rects_overlap(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


@dataclass
class Player:
    x: float = WIDTH / 2 - PLAYER_W / 2
    y: float = HEIGHT - 78
    w: float = PLAYER_W
    h: float = PLAYER_H
    lives: int = 3
    weapon: int = 1
    bombs: int = 1
    cooldown: int = 0
    invincible: int = 0
    alive: bool = True

    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)

    def center(self) -> tuple[float, float]:
        return (self.x + self.w / 2, self.y + self.h / 2)


@dataclass
class Bullet:
    x: float
    y: float
    vx: float
    vy: float
    w: float
    h: float
    damage: int
    friendly: bool
    alive: bool = True

    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)


@dataclass
class Enemy:
    x: float
    y: float
    vx: float
    vy: float
    w: float
    h: float
    hp: int
    fire_timer: int
    score: int
    kind: str
    alive: bool = True

    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)


@dataclass
class Boss:
    x: float
    y: float
    vx: float
    w: float
    h: float
    hp: int
    max_hp: int
    fire_timer: int
    name: str
    alive: bool = True

    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)


@dataclass
class Item:
    x: float
    y: float
    kind: str
    vy: float = 1.6
    w: float = 18
    h: float = 18
    alive: bool = True

    def rect(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.w, self.h)


@dataclass
class Battle:
    level: int = 1
    scroll: float = 0.0
    player: Player = field(default_factory=Player)
    enemies: list[Enemy] = field(default_factory=list)
    bullets: list[Bullet] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    boss: Boss | None = None
    spawned: int = 0
    spawn_timer: int = 0
    score: int = 0
    cleared: bool = False
    failed: bool = False
    rng: Random = field(default_factory=Random)

    def spec(self) -> dict:
        return level_spec(self.level)


def new_battle(level: int = 1, rng: Random | None = None, carry: Player | None = None) -> Battle:
    player = Player()
    if carry is not None:
        player.lives = carry.lives
        player.weapon = carry.weapon
        player.bombs = carry.bombs
        player.x = WIDTH / 2 - PLAYER_W / 2
        player.y = HEIGHT - 78
    return Battle(level=level, player=player, rng=rng or Random())


def move_player(battle: Battle, dx: float, dy: float) -> None:
    player = battle.player
    if not player.alive:
        return
    player.x = min(WIDTH - player.w, max(0.0, player.x + dx))
    player.y = min(HEIGHT - player.h - 8, max(HEIGHT * 0.45, player.y + dy))


def fire_player(battle: Battle) -> None:
    player = battle.player
    if not player.alive or player.cooldown > 0:
        return
    cx, _ = player.center()
    for x, y, vx, vy, damage in player_shot_specs(cx, player.y, player.weapon):
        battle.bullets.append(Bullet(x - 3, y, vx, vy, 6, 12, damage, True))
    player.cooldown = fire_cooldown(player.weapon)


def use_bomb(battle: Battle) -> bool:
    player = battle.player
    if not player.alive or player.bombs <= 0:
        return False
    player.bombs -= 1
    for enemy in battle.enemies:
        if enemy.alive:
            enemy.hp -= 8
            if enemy.hp <= 0:
                _kill_enemy(battle, enemy, drop=False)
    if battle.boss and battle.boss.alive:
        battle.boss.hp -= 18
        if battle.boss.hp <= 0:
            _kill_boss(battle)
    for bullet in battle.bullets:
        if not bullet.friendly:
            bullet.alive = False
    return True


def apply_item(battle: Battle, kind: str) -> None:
    player = battle.player
    if kind == "P":
        player.weapon = min(MAX_WEAPON, player.weapon + 1)
    elif kind == "B":
        player.bombs = min(3, player.bombs + 1)


def tick(battle: Battle, dx: float = 0.0, dy: float = 0.0, bomb: bool = False) -> None:
    if battle.cleared or battle.failed:
        return
    spec = battle.spec()
    battle.scroll = (battle.scroll + spec["scroll"]) % HEIGHT
    player = battle.player
    if player.cooldown > 0:
        player.cooldown -= 1
    if player.invincible > 0:
        player.invincible -= 1
    move_player(battle, dx, dy)
    fire_player(battle)
    if bomb:
        use_bomb(battle)
    _spawn(battle)
    _move_enemies(battle)
    _move_boss(battle)
    _move_items(battle)
    _move_bullets(battle)
    _resolve_hits(battle)
    _cleanup(battle)
    if player.lives <= 0:
        player.alive = False
        battle.failed = True
    if battle.boss is not None and not battle.boss.alive and battle.spawned >= spec["wave"]:
        battle.cleared = True


def _spawn(battle: Battle) -> None:
    spec = battle.spec()
    if battle.boss is not None:
        return
    if battle.spawned >= spec["wave"]:
        if not any(enemy.alive for enemy in battle.enemies):
            _spawn_boss(battle)
        return
    battle.spawn_timer += 1
    if battle.spawn_timer < 36:
        return
    battle.spawn_timer = 0
    kind = "scout" if battle.rng.random() < 0.7 else "zigzag"
    x = battle.rng.uniform(20, WIDTH - 52)
    vx = 0.0 if kind == "scout" else battle.rng.choice((-1.4, 1.4))
    battle.enemies.append(
        Enemy(
            x=x,
            y=-36,
            vx=vx,
            vy=spec["enemy_speed"],
            w=32,
            h=32,
            hp=spec["enemy_hp"],
            fire_timer=battle.rng.randint(20, spec["enemy_fire"]),
            score=20 + battle.level * 5,
            kind=kind,
        )
    )
    battle.spawned += 1


def _spawn_boss(battle: Battle) -> None:
    spec = battle.spec()
    battle.boss = Boss(
        x=WIDTH / 2 - 48,
        y=36,
        vx=1.4 + battle.level * 0.2,
        w=96,
        h=64,
        hp=spec["boss_hp"],
        max_hp=spec["boss_hp"],
        fire_timer=30,
        name=spec["boss_name"],
    )


def _move_enemies(battle: Battle) -> None:
    spec = battle.spec()
    for enemy in battle.enemies:
        if not enemy.alive:
            continue
        enemy.x += enemy.vx
        enemy.y += enemy.vy
        if enemy.kind == "zigzag" and (enemy.x < 8 or enemy.x > WIDTH - enemy.w - 8):
            enemy.vx *= -1
        enemy.fire_timer -= 1
        if enemy.fire_timer <= 0 and enemy.y > 20:
            enemy.fire_timer = spec["enemy_fire"]
            cx = enemy.x + enemy.w / 2
            battle.bullets.append(Bullet(cx - 3, enemy.y + enemy.h, 0.0, 4.2 + battle.level * 0.2, 6, 10, 1, False))
        if enemy.y > HEIGHT + 20:
            enemy.alive = False


def _move_boss(battle: Battle) -> None:
    boss = battle.boss
    if boss is None or not boss.alive:
        return
    boss.x += boss.vx
    if boss.x < 12 or boss.x > WIDTH - boss.w - 12:
        boss.vx *= -1
        boss.x = min(WIDTH - boss.w - 12, max(12.0, boss.x))
    boss.fire_timer -= 1
    if boss.fire_timer > 0:
        return
    boss.fire_timer = max(18, 36 - battle.level * 3)
    cx = boss.x + boss.w / 2
    cy = boss.y + boss.h
    pattern = battle.level
    shots = [(0.0, 4.6)]
    if pattern >= 2:
        shots.extend(((-1.8, 4.2), (1.8, 4.2)))
    if pattern >= 3:
        shots.extend(((-3.0, 3.6), (3.0, 3.6)))
    if pattern >= 4:
        shots.append((0.0, 5.4))
    if pattern >= 5:
        shots.extend(((-2.2, 5.0), (2.2, 5.0)))
    for vx, vy in shots:
        battle.bullets.append(Bullet(cx - 4, cy, vx, vy, 8, 12, 1, False))


def _move_items(battle: Battle) -> None:
    for item in battle.items:
        if item.alive:
            item.y += item.vy
            if item.y > HEIGHT:
                item.alive = False


def _move_bullets(battle: Battle) -> None:
    for bullet in battle.bullets:
        if not bullet.alive:
            continue
        bullet.x += bullet.vx
        bullet.y += bullet.vy
        if bullet.y < -20 or bullet.y > HEIGHT + 20 or bullet.x < -20 or bullet.x > WIDTH + 20:
            bullet.alive = False


def _resolve_hits(battle: Battle) -> None:
    player = battle.player
    for bullet in battle.bullets:
        if not bullet.alive:
            continue
        if bullet.friendly:
            for enemy in battle.enemies:
                if enemy.alive and rects_overlap(bullet.rect(), enemy.rect()):
                    enemy.hp -= bullet.damage
                    bullet.alive = False
                    if enemy.hp <= 0:
                        _kill_enemy(battle, enemy, drop=True)
                    break
            if bullet.alive and battle.boss and battle.boss.alive and rects_overlap(bullet.rect(), battle.boss.rect()):
                battle.boss.hp -= bullet.damage
                bullet.alive = False
                if battle.boss.hp <= 0:
                    _kill_boss(battle)
        elif player.alive and player.invincible <= 0 and rects_overlap(bullet.rect(), player.rect()):
            bullet.alive = False
            _hurt_player(battle)
    if player.alive and player.invincible <= 0:
        for enemy in battle.enemies:
            if enemy.alive and rects_overlap(player.rect(), enemy.rect()):
                enemy.alive = False
                _hurt_player(battle)
                break
        if battle.boss and battle.boss.alive and rects_overlap(player.rect(), battle.boss.rect()):
            _hurt_player(battle)
    if player.alive:
        for item in battle.items:
            if item.alive and rects_overlap(player.rect(), item.rect()):
                item.alive = False
                apply_item(battle, item.kind)


def _hurt_player(battle: Battle) -> None:
    player = battle.player
    player.lives -= 1
    player.invincible = 70
    player.weapon = max(1, player.weapon - 1)


def _kill_enemy(battle: Battle, enemy: Enemy, drop: bool) -> None:
    if not enemy.alive:
        return
    enemy.alive = False
    battle.score += enemy.score
    if drop and battle.rng.random() < 0.38:
        kind = "P" if battle.rng.random() < 0.55 else "B"
        battle.items.append(Item(enemy.x + 6, enemy.y + 6, kind))


def _kill_boss(battle: Battle) -> None:
    boss = battle.boss
    if boss is None or not boss.alive:
        return
    boss.alive = False
    battle.score += 200 + battle.level * 80
    battle.items.append(Item(boss.x + 20, boss.y + 20, "P"))
    battle.items.append(Item(boss.x + 56, boss.y + 20, "B"))


def _cleanup(battle: Battle) -> None:
    battle.enemies = [enemy for enemy in battle.enemies if enemy.alive]
    battle.bullets = [bullet for bullet in battle.bullets if bullet.alive]
    battle.items = [item for item in battle.items if item.alive]
