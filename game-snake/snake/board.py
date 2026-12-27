"""贪吃蛇棋盘：队列身体、转向和食物。"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from random import Random

COLS = 24
ROWS = 20

DIRECTIONS = {
    "up": (0, -1),
    "down": (0, 1),
    "left": (-1, 0),
    "right": (1, 0),
}
OPPOSITE = {"up": "down", "down": "up", "left": "right", "right": "left"}

Cell = tuple[int, int]


@dataclass
class SnakeGame:
    body: deque[Cell] = field(default_factory=deque)
    direction: str = "right"
    pending: str = "right"
    food: Cell = (0, 0)
    score: int = 0
    alive: bool = True
    grown: bool = False
    rng: Random = field(default_factory=Random)

    def head(self) -> Cell:
        return self.body[0]

    def occupied(self) -> set[Cell]:
        return set(self.body)


def new_game(rng: Random | None = None) -> SnakeGame:
    game = SnakeGame(rng=rng or Random())
    start_x, start_y = COLS // 2, ROWS // 2
    game.body = deque([(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)])
    game.direction = "right"
    game.pending = "right"
    place_food(game)
    return game


def turn(game: SnakeGame, direction: str) -> None:
    if direction not in DIRECTIONS:
        return
    if direction == OPPOSITE[game.direction]:
        return
    game.pending = direction


def step(game: SnakeGame) -> None:
    if not game.alive:
        return
    game.direction = game.pending
    dx, dy = DIRECTIONS[game.direction]
    hx, hy = game.head()
    nxt = (hx + dx, hy + dy)
    game.grown = False
    if not in_bounds(nxt) or hits_self(game, nxt):
        game.alive = False
        return
    game.body.appendleft(nxt)
    if nxt == game.food:
        game.score += 10
        game.grown = True
        if len(game.body) == COLS * ROWS:
            game.food = (-1, -1)
            return
        place_food(game)
    else:
        game.body.pop()


def hits_self(game: SnakeGame, cell: Cell) -> bool:
    body = list(game.body)
    # 不吃食物时尾巴会离开，所以新头可以走进当前尾巴那一格。
    blocked = set(body[:-1] if cell != game.food else body)
    return cell in blocked


def in_bounds(cell: Cell) -> bool:
    x, y = cell
    return 0 <= x < COLS and 0 <= y < ROWS


def place_food(game: SnakeGame) -> None:
    empty = [(x, y) for y in range(ROWS) for x in range(COLS) if (x, y) not in game.body]
    if not empty:
        game.food = (-1, -1)
        return
    game.food = game.rng.choice(empty)


def neighbors(cell: Cell) -> list[Cell]:
    x, y = cell
    result = []
    for dx, dy in DIRECTIONS.values():
        nxt = (x + dx, y + dy)
        if in_bounds(nxt):
            result.append(nxt)
    return result
