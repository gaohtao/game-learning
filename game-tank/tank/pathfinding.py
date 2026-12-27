"""坦克格子地图上的 A* 寻路。"""

from __future__ import annotations

import heapq

from tank.world import DIR_ORDER, DIRS, World, walkable

Node = tuple[int, int]


def astar(world: World, start: Node, goal: Node) -> list[Node] | None:
    if start == goal:
        return [start]
    if not walkable(world, goal[0], goal[1]) and goal != start:
        # 目标格如果被基地或墙占据，改寻邻近可走格。
        neighbor = _nearest_walkable(world, goal)
        if neighbor is None:
            return None
        goal = neighbor
    heap: list[tuple[int, int, Node]] = []
    heapq.heappush(heap, (_heuristic(start, goal), 0, start))
    previous: dict[Node, Node | None] = {start: None}
    best_g = {start: 0}
    counter = 0
    while heap:
        _f, g, current = heapq.heappop(heap)
        if g > best_g.get(current, g):
            continue
        if current == goal:
            return _reconstruct(previous, current)
        for direction in DIR_ORDER:
            dx, dy = DIRS[direction]
            nxt = (current[0] + dx, current[1] + dy)
            if not walkable(world, nxt[0], nxt[1]):
                continue
            next_g = g + 1
            if nxt in best_g and next_g >= best_g[nxt]:
                continue
            best_g[nxt] = next_g
            previous[nxt] = current
            counter += 1
            heapq.heappush(heap, (next_g + _heuristic(nxt, goal), next_g, nxt))
            _ = counter
    return None


def next_direction(world: World, start: Node, goal: Node) -> str | None:
    path = astar(world, start, goal)
    if not path or len(path) < 2:
        return None
    dx = path[1][0] - path[0][0]
    dy = path[1][1] - path[0][1]
    for direction, delta in DIRS.items():
        if delta == (dx, dy):
            return direction
    return None


def _heuristic(a: Node, b: Node) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _nearest_walkable(world: World, goal: Node) -> Node | None:
    best = None
    best_dist = 10**9
    for row in range(world.rows):
        for col in range(world.cols):
            if not walkable(world, col, row):
                continue
            dist = abs(col - goal[0]) + abs(row - goal[1])
            if dist < best_dist:
                best = (col, row)
                best_dist = dist
    return best


def _reconstruct(previous: dict[Node, Node | None], goal: Node) -> list[Node]:
    path = [goal]
    current = goal
    while previous[current] is not None:
        current = previous[current]  # type: ignore[assignment]
        path.append(current)
    path.reverse()
    return path
