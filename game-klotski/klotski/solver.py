"""华容道搜索：深度优先、广度优先和 A*。"""

from __future__ import annotations

import heapq
from collections import deque

from klotski.board import (
    GOAL_COL,
    GOAL_ROW,
    State,
    apply_move,
    canonical,
    is_won,
    legal_moves,
)

Move = tuple[int, str]
ALGORITHMS = ("bfs", "dfs", "astar")
ALGORITHM_LABELS = {"bfs": "广度优先", "dfs": "深度优先", "astar": "A*"}


def solve(state: State, algorithm: str = "astar", max_nodes: int = 400000) -> list[Move] | None:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"未知算法: {algorithm}")
    if is_won(state):
        return []
    if algorithm == "bfs":
        return _bfs(state, max_nodes)
    if algorithm == "dfs":
        return _dfs(state, max_nodes)
    return _astar(state, max_nodes)


def choose_move(state: State, algorithm: str = "astar") -> Move | None:
    path = solve(state, algorithm=algorithm)
    if not path:
        return None
    return path[0]


def _bfs(start: State, max_nodes: int) -> list[Move] | None:
    queue: deque[State] = deque([start])
    start_key = canonical(start)
    previous: dict[tuple, tuple[State, Move] | None] = {start_key: None}
    while queue:
        if len(previous) > max_nodes:
            return None
        state = queue.popleft()
        for move in legal_moves(state):
            nxt = apply_move(state, move[0], move[1])
            key = canonical(nxt)
            if key in previous:
                continue
            previous[key] = (state, move)
            if is_won(nxt):
                return _reconstruct(previous, nxt)
            queue.append(nxt)
    return None


def _dfs(start: State, max_nodes: int) -> list[Move] | None:
    stack: list[tuple[State, list[Move]]] = [(start, [])]
    visited: set[tuple] = set()
    while stack:
        if len(visited) > max_nodes:
            return None
        state, path = stack.pop()
        key = canonical(state)
        if key in visited:
            continue
        visited.add(key)
        if is_won(state):
            return path
        for move in reversed(legal_moves(state)):
            nxt = apply_move(state, move[0], move[1])
            if canonical(nxt) not in visited:
                stack.append((nxt, path + [move]))
    return None


def _astar(start: State, max_nodes: int) -> list[Move] | None:
    heap: list[tuple[int, int, int, State]] = []
    counter = 0
    start_key = canonical(start)
    heapq.heappush(heap, (_heuristic(start), 0, counter, start))
    previous: dict[tuple, tuple[State, Move] | None] = {start_key: None}
    best_g: dict[tuple, int] = {start_key: 0}
    while heap:
        if len(best_g) > max_nodes:
            return None
        _f, g, _counter, state = heapq.heappop(heap)
        key = canonical(state)
        if g > best_g.get(key, g):
            continue
        if is_won(state):
            return _reconstruct(previous, state)
        for move in legal_moves(state):
            nxt = apply_move(state, move[0], move[1])
            next_key = canonical(nxt)
            next_g = g + 1
            if next_key in best_g and next_g >= best_g[next_key]:
                continue
            best_g[next_key] = next_g
            previous[next_key] = (state, move)
            counter += 1
            heapq.heappush(heap, (next_g + _heuristic(nxt), next_g, counter, nxt))
    return None


def _heuristic(state: State) -> int:
    row, col = state[0]
    return abs(row - GOAL_ROW) + abs(col - GOAL_COL)


def _reconstruct(
    previous: dict[tuple, tuple[State, Move] | None],
    goal: State,
) -> list[Move]:
    path: list[Move] = []
    state: State | None = goal
    while state is not None:
        item = previous[canonical(state)]
        if item is None:
            break
        parent, move = item
        path.append(move)
        state = parent
    path.reverse()
    return path
