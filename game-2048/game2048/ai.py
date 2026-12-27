"""自动演示用的局面思考：根据当前棋盘选择下一步，目标是合成 2048。"""

from __future__ import annotations

from game2048.board import (
    DIRECTIONS,
    SIZE,
    clone_board,
    empty_cells,
    has_move,
    max_tile,
    move,
)

GOAL_TILE = 2048
SEARCH_DEPTH = 2
MAX_CHANCE_CELLS = 6
DIRECTION_LABELS = {
    "left": "左",
    "right": "右",
    "up": "上",
    "down": "下",
}


def available_moves(board: list[list[int]]) -> list[str]:
    result: list[str] = []
    for direction in DIRECTIONS:
        _new_board, _gained, changed = move(board, direction)
        if changed:
            result.append(direction)
    return result


def choose_move(board: list[list[int]], depth: int = SEARCH_DEPTH) -> str | None:
    """评估每个合法方向，返回当前局面下最有利于合成 2048 的一步。"""
    best_direction = None
    best_score = float("-inf")
    for direction in available_moves(board):
        next_board, gained, _changed = move(board, direction)
        score = gained + _expect_after_spawn(next_board, depth - 1)
        if max_tile(next_board) >= GOAL_TILE:
            score += 100000
        if score > best_score:
            best_score = score
            best_direction = direction
    return best_direction


def _expect_after_spawn(board: list[list[int]], depth: int) -> float:
    cells = empty_cells(board)
    if not cells:
        return _evaluate(board) if depth <= 0 or not has_move(board) else _best_player_score(board, depth)

    if len(cells) > MAX_CHANCE_CELLS:
        step = max(1, len(cells) // MAX_CHANCE_CELLS)
        sampled = cells[::step][:MAX_CHANCE_CELLS]
    else:
        sampled = cells
    total = 0.0
    for row, col in sampled:
        for value, probability in ((2, 0.9), (4, 0.1)):
            spawned = clone_board(board)
            spawned[row][col] = value
            if depth <= 0 or not has_move(spawned):
                total += probability * _evaluate(spawned)
            else:
                total += probability * _best_player_score(spawned, depth)
    return total / len(sampled)


def _best_player_score(board: list[list[int]], depth: int) -> float:
    best = float("-inf")
    moved = False
    for direction in DIRECTIONS:
        next_board, gained, changed = move(board, direction)
        if not changed:
            continue
        moved = True
        score = gained + _expect_after_spawn(next_board, depth - 1)
        if score > best:
            best = score
    if not moved:
        return _evaluate(board)
    return best


def _evaluate(board: list[list[int]]) -> float:
    empty = len(empty_cells(board))
    highest = max_tile(board)
    score = empty * 300.0
    score += highest * 8.0
    score += _corner_bonus(board, highest)
    score += _monotonicity(board) * 40.0
    score -= _smoothness(board) * 8.0
    score += _merge_potential(board) * 20.0
    if highest >= GOAL_TILE:
        score += 100000.0
    return score


def _corner_bonus(board: list[list[int]], highest: int) -> float:
    corners = (board[0][0], board[0][SIZE - 1], board[SIZE - 1][0], board[SIZE - 1][SIZE - 1])
    if highest in corners:
        return highest * 12.0
    return -highest * 4.0


def _smoothness(board: list[list[int]]) -> float:
    penalty = 0.0
    for row in range(SIZE):
        for col in range(SIZE):
            value = board[row][col]
            if value == 0:
                continue
            if col + 1 < SIZE and board[row][col + 1]:
                penalty += abs(value - board[row][col + 1])
            if row + 1 < SIZE and board[row + 1][col]:
                penalty += abs(value - board[row + 1][col])
    return penalty


def _monotonicity(board: list[list[int]]) -> float:
    totals = [0.0, 0.0, 0.0, 0.0]
    for row in range(SIZE):
        for col in range(SIZE - 1):
            current = board[row][col]
            nxt = board[row][col + 1]
            if current > nxt:
                totals[0] += nxt - current
            else:
                totals[1] += current - nxt
    for col in range(SIZE):
        for row in range(SIZE - 1):
            current = board[row][col]
            nxt = board[row + 1][col]
            if current > nxt:
                totals[2] += nxt - current
            else:
                totals[3] += current - nxt
    return max(totals[0], totals[1]) + max(totals[2], totals[3])


def _merge_potential(board: list[list[int]]) -> int:
    merges = 0
    for row in range(SIZE):
        for col in range(SIZE):
            value = board[row][col]
            if value == 0:
                continue
            if col + 1 < SIZE and board[row][col + 1] == value:
                merges += 1
            if row + 1 < SIZE and board[row + 1][col] == value:
                merges += 1
    return merges
