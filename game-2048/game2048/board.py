"""4x4 棋盘：用二维数组表示局面，并实现滑动、合并、生成与胜负判断。"""

from __future__ import annotations

import random
from typing import Callable, Iterable

SIZE = 4
WIN_TILE = 2048
DIRECTIONS = ("left", "right", "up", "down")

RngChoice = Callable[[list], object]
RngRandom = Callable[[], float]


def empty_board() -> list[list[int]]:
    return [[0] * SIZE for _ in range(SIZE)]


def clone_board(board: list[list[int]]) -> list[list[int]]:
    return [row[:] for row in board]


def boards_equal(left: list[list[int]], right: list[list[int]]) -> bool:
    return left == right


def slide_line_left(line: list[int]) -> tuple[list[int], int]:
    """把一行向左压缩并合并，返回新行和得分增量。"""
    compact = [value for value in line if value != 0]
    merged: list[int] = []
    score = 0
    index = 0
    while index < len(compact):
        if index + 1 < len(compact) and compact[index] == compact[index + 1]:
            value = compact[index] * 2
            merged.append(value)
            score += value
            index += 2
        else:
            merged.append(compact[index])
            index += 1
    merged.extend([0] * (len(line) - len(merged)))
    return merged, score


def _reverse_line(line: list[int]) -> list[int]:
    return list(reversed(line))


def _get_col(board: list[list[int]], col: int) -> list[int]:
    return [board[row][col] for row in range(SIZE)]


def _set_col(board: list[list[int]], col: int, values: list[int]) -> None:
    for row in range(SIZE):
        board[row][col] = values[row]


def move(board: list[list[int]], direction: str) -> tuple[list[list[int]], int, bool]:
    if direction not in DIRECTIONS:
        raise ValueError(f"未知方向: {direction}")

    result = clone_board(board)
    gained = 0

    if direction in ("left", "right"):
        for row in range(SIZE):
            line = result[row]
            working = line if direction == "left" else _reverse_line(line)
            slid, score = slide_line_left(working)
            result[row] = slid if direction == "left" else _reverse_line(slid)
            gained += score
    else:
        for col in range(SIZE):
            line = _get_col(result, col)
            working = line if direction == "up" else _reverse_line(line)
            slid, score = slide_line_left(working)
            restored = slid if direction == "up" else _reverse_line(slid)
            _set_col(result, col, restored)
            gained += score

    changed = not boards_equal(board, result)
    return result, gained, changed


def empty_cells(board: list[list[int]]) -> list[tuple[int, int]]:
    cells: list[tuple[int, int]] = []
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] == 0:
                cells.append((row, col))
    return cells


def spawn_tile(
    board: list[list[int]],
    choice: RngChoice | None = None,
    random_fn: RngRandom | None = None,
) -> tuple[int, int, int] | None:
    cells = empty_cells(board)
    if not cells:
        return None
    pick = choice or random.choice
    rand = random_fn or random.random
    row, col = pick(cells)  # type: ignore[misc]
    value = 2 if rand() < 0.9 else 4
    board[row][col] = value
    return row, col, value


def max_tile(board: list[list[int]]) -> int:
    return max(value for row in board for value in row)


def has_won(board: list[list[int]], target: int = WIN_TILE) -> bool:
    return max_tile(board) >= target


def has_move(board: list[list[int]]) -> bool:
    if empty_cells(board):
        return True
    for row in range(SIZE):
        for col in range(SIZE):
            value = board[row][col]
            if col + 1 < SIZE and board[row][col + 1] == value:
                return True
            if row + 1 < SIZE and board[row + 1][col] == value:
                return True
    return False


def iter_cells(board: list[list[int]]) -> Iterable[tuple[int, int, int]]:
    for row in range(SIZE):
        for col in range(SIZE):
            yield row, col, board[row][col]
