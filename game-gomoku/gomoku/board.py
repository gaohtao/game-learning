"""15×15 五子棋棋盘。"""

from __future__ import annotations

SIZE = 15
EMPTY = 0
BLACK = 1
WHITE = 2
DIRS = ((1, 0), (0, 1), (1, 1), (1, -1))


def new_board() -> list[list[int]]:
    return [[EMPTY for _ in range(SIZE)] for _ in range(SIZE)]


def in_bounds(row: int, col: int) -> bool:
    return 0 <= row < SIZE and 0 <= col < SIZE


def place(board: list[list[int]], row: int, col: int, stone: int) -> bool:
    if not in_bounds(row, col) or board[row][col] != EMPTY:
        return False
    board[row][col] = stone
    return True


def winner_at(board: list[list[int]], row: int, col: int) -> int:
    stone = board[row][col]
    if stone == EMPTY:
        return EMPTY
    for dr, dc in DIRS:
        count = 1
        count += _count(board, row, col, dr, dc, stone)
        count += _count(board, row, col, -dr, -dc, stone)
        if count >= 5:
            return stone
    return EMPTY


def is_full(board: list[list[int]]) -> bool:
    return all(cell != EMPTY for row in board for cell in row)


def _count(board: list[list[int]], row: int, col: int, dr: int, dc: int, stone: int) -> int:
    total = 0
    r, c = row + dr, col + dc
    while in_bounds(r, c) and board[r][c] == stone:
        total += 1
        r += dr
        c += dc
    return total
