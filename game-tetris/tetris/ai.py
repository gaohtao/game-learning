"""俄罗斯方块自动演示：枚举落点，用高度、空洞和消行打分。"""

from __future__ import annotations

from tetris.board import COLS, ROWS, clear_rows, drop_row, fits, lock_piece
from tetris.pieces import ROTATIONS

Placement = tuple[int, int]


def choose_placement(board: list[list[str]], piece_id: str) -> Placement | None:
    best: Placement | None = None
    best_score = float("-inf")
    for rotation in range(len(ROTATIONS[piece_id])):
        for col in range(-2, COLS):
            if not fits(board, piece_id, rotation, 0, col) and not fits(board, piece_id, rotation, -1, col):
                continue
            row = 0 if fits(board, piece_id, rotation, 0, col) else -1
            if not fits(board, piece_id, rotation, row, col):
                continue
            landed = drop_row(board, piece_id, rotation, row, col)
            locked = lock_piece(board, piece_id, rotation, landed, col)
            cleared_board, lines = clear_rows(locked)
            score = evaluate(cleared_board, lines)
            if score > best_score:
                best_score = score
                best = (rotation, col)
    return best


def evaluate(board: list[list[str]], lines: int) -> float:
    heights = column_heights(board)
    holes = count_holes(board, heights)
    bumpiness = sum(abs(heights[index] - heights[index + 1]) for index in range(COLS - 1))
    aggregate = sum(heights)
    return 0.76 * lines - 0.51 * holes - 0.36 * aggregate - 0.18 * bumpiness


def column_heights(board: list[list[str]]) -> list[int]:
    heights = [0] * COLS
    for col in range(COLS):
        for row in range(ROWS):
            if board[row][col]:
                heights[col] = ROWS - row
                break
    return heights


def count_holes(board: list[list[str]], heights: list[int] | None = None) -> int:
    column_height = heights or column_heights(board)
    holes = 0
    for col in range(COLS):
        seen_block = False
        for row in range(ROWS):
            if board[row][col]:
                seen_block = True
            elif seen_block:
                holes += 1
        if column_height[col] == 0:
            continue
    return holes
