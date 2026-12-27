"""用广度优先搜索求解推箱子，并给出下一步。"""

from __future__ import annotations

from collections import deque

from sokoban.board import DIRECTIONS, LevelMap, is_corner_deadlock, is_won, try_move

State = tuple[tuple[int, int], frozenset[tuple[int, int]]]


def solve(level: LevelMap, max_states: int = 250000) -> list[str] | None:
    start: State = (level.player, level.boxes)
    if is_won(level, level.boxes):
        return []
    queue: deque[State] = deque([start])
    previous: dict[State, tuple[State, str] | None] = {start: None}
    while queue:
        if len(previous) > max_states:
            return None
        player, boxes = queue.popleft()
        for direction in DIRECTIONS:
            moved = try_move(level, player, boxes, direction)
            if moved is None:
                continue
            next_player, next_boxes, _pushed = moved
            nxt: State = (next_player, next_boxes)
            if nxt in previous:
                continue
            if is_corner_deadlock(level, next_boxes):
                continue
            previous[nxt] = ((player, boxes), direction)
            if is_won(level, next_boxes):
                return _reconstruct(previous, nxt)
            queue.append(nxt)
    return None


def choose_move(level: LevelMap, player: tuple[int, int], boxes: frozenset[tuple[int, int]]) -> str | None:
    snapshot = LevelMap(
        name=level.name,
        rows=level.rows,
        cols=level.cols,
        walls=level.walls,
        targets=level.targets,
        boxes=boxes,
        player=player,
        grid=level.grid,
    )
    path = solve(snapshot)
    if not path:
        return None
    return path[0]


def _reconstruct(
    previous: dict[State, tuple[State, str] | None],
    goal: State,
) -> list[str]:
    path: list[str] = []
    current: State | None = goal
    while current is not None:
        item = previous[current]
        if item is None:
            break
        parent, direction = item
        path.append(direction)
        current = parent
    path.reverse()
    return path
