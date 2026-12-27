"""自动策略：先找能活下来的食物路径，否则追尾巴。"""

from __future__ import annotations

from collections import deque

from snake.board import DIRECTIONS, Cell, SnakeGame, neighbors


def choose_direction(game: SnakeGame) -> str:
    path = safe_path_to_food(game)
    if path:
        return direction_between(game.head(), path[0])
    tail_path = path_to_cell(game, game.body[-1], ignore_tail=True)
    if tail_path:
        return direction_between(game.head(), tail_path[0])
    safest = safest_direction(game)
    return safest or game.direction


def safe_path_to_food(game: SnakeGame) -> list[Cell] | None:
    path = path_to_cell(game, game.food, ignore_tail=True)
    if not path:
        return None
    future = simulate(game, path)
    if future is None:
        return None
    if path_to_cell(future, future.body[-1], ignore_tail=True) or future.food == (-1, -1):
        return path
    return None


def path_to_cell(game: SnakeGame, goal: Cell, ignore_tail: bool) -> list[Cell] | None:
    start = game.head()
    blocked = set(game.body)
    if ignore_tail:
        blocked.discard(game.body[-1])
    blocked.discard(start)
    if goal in blocked or goal == (-1, -1):
        return None
    queue: deque[Cell] = deque([start])
    previous: dict[Cell, Cell | None] = {start: None}
    while queue:
        cell = queue.popleft()
        if cell == goal:
            return _reconstruct(previous, goal)[1:]
        for nxt in neighbors(cell):
            if nxt in previous or nxt in blocked:
                continue
            previous[nxt] = cell
            queue.append(nxt)
    return None


def simulate(game: SnakeGame, path: list[Cell]) -> SnakeGame | None:
    from copy import deepcopy

    future = deepcopy(game)
    for cell in path:
        direction = direction_between(future.head(), cell)
        future.pending = direction
        from snake.board import step

        step(future)
        if not future.alive:
            return None
    return future


def safest_direction(game: SnakeGame) -> str | None:
    best_dir = None
    best_space = -1
    hx, hy = game.head()
    for name, (dx, dy) in DIRECTIONS.items():
        nxt = (hx + dx, hy + dy)
        if not _can_enter(game, nxt):
            continue
        space = reachable_space(game, nxt)
        if space > best_space:
            best_space = space
            best_dir = name
    return best_dir


def reachable_space(game: SnakeGame, start: Cell) -> int:
    blocked = set(game.body)
    blocked.discard(game.body[-1])
    seen = {start}
    queue: deque[Cell] = deque([start])
    while queue:
        cell = queue.popleft()
        for nxt in neighbors(cell):
            if nxt in seen or nxt in blocked:
                continue
            seen.add(nxt)
            queue.append(nxt)
    return len(seen)


def direction_between(src: Cell, dst: Cell) -> str:
    dx = dst[0] - src[0]
    dy = dst[1] - src[1]
    for name, delta in DIRECTIONS.items():
        if delta == (dx, dy):
            return name
    return "right"


def _can_enter(game: SnakeGame, cell: Cell) -> bool:
    from snake.board import hits_self, in_bounds

    return in_bounds(cell) and not hits_self(game, cell)


def _reconstruct(previous: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    path: list[Cell] = []
    cell: Cell | None = goal
    while cell is not None:
        path.append(cell)
        cell = previous[cell]
    path.reverse()
    return path
