"""棋盘占位、碰撞、锁定和消行。"""

from __future__ import annotations

from tetris.pieces import cells_of

ROWS = 20
COLS = 10
KICKS = ((0, 0), (0, -1), (0, 1), (0, -2), (0, 2), (-1, 0), (1, 0))

Board = list[list[str]]


def empty_board() -> Board:
    return [[""] * COLS for _ in range(ROWS)]


def clone_board(board: Board) -> Board:
    return [row[:] for row in board]


def occupied_cells(piece_id: str, rotation: int, row: int, col: int) -> list[tuple[int, int]]:
    return [(row + d_row, col + d_col) for d_row, d_col in cells_of(piece_id, rotation)]


def fits(board: Board, piece_id: str, rotation: int, row: int, col: int) -> bool:
    for cell_row, cell_col in occupied_cells(piece_id, rotation, row, col):
        if cell_col < 0 or cell_col >= COLS or cell_row >= ROWS:
            return False
        if cell_row < 0:
            continue
        if board[cell_row][cell_col]:
            return False
    return True


def lock_piece(board: Board, piece_id: str, rotation: int, row: int, col: int) -> Board:
    next_board = clone_board(board)
    for cell_row, cell_col in occupied_cells(piece_id, rotation, row, col):
        if 0 <= cell_row < ROWS and 0 <= cell_col < COLS:
            next_board[cell_row][cell_col] = piece_id
    return next_board


def full_rows(board: Board) -> list[int]:
    return [index for index, row in enumerate(board) if all(row)]


def clear_rows(board: Board, rows: list[int] | None = None) -> tuple[Board, int]:
    target = set(rows if rows is not None else full_rows(board))
    kept = [row[:] for index, row in enumerate(board) if index not in target]
    cleared = ROWS - len(kept)
    next_board = [[""] * COLS for _ in range(cleared)] + kept
    return next_board, cleared


def try_rotate(
    board: Board,
    piece_id: str,
    rotation: int,
    row: int,
    col: int,
    delta: int,
) -> tuple[int, int, int] | None:
    next_rotation = rotation + delta
    for kick_row, kick_col in KICKS:
        next_row = row + kick_row
        next_col = col + kick_col
        if fits(board, piece_id, next_rotation, next_row, next_col):
            return next_rotation, next_row, next_col
    return None


def drop_row(board: Board, piece_id: str, rotation: int, row: int, col: int) -> int:
    current = row
    while fits(board, piece_id, rotation, current + 1, col):
        current += 1
    return current


def spawn_col(piece_id: str, rotation: int = 0) -> int:
    cells = cells_of(piece_id, rotation)
    width = max(col for _row, col in cells) + 1
    return max(0, (COLS - width) // 2)


def cell_from_pixel(
    x: int,
    y: int,
    origin_x: int,
    origin_y: int,
    cell: int,
) -> tuple[int, int] | None:
    if cell <= 0:
        return None
    col = (x - origin_x) // cell
    row = (y - origin_y) // cell
    if 0 <= row < ROWS and 0 <= col < COLS:
        return row, col
    return None
