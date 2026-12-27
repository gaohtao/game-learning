from tetris.board import (
    COLS,
    ROWS,
    cell_from_pixel,
    clear_rows,
    drop_row,
    empty_board,
    fits,
    full_rows,
    lock_piece,
)
from tetris.pieces import cells_of


def test_empty_board_size():
    board = empty_board()
    assert len(board) == ROWS
    assert all(len(row) == COLS for row in board)


def test_piece_cannot_move_through_wall():
    board = empty_board()
    assert fits(board, "O", 0, 0, 0)
    assert fits(board, "O", 0, 0, -1) is False
    assert fits(board, "O", 0, 0, COLS - 1) is False


def test_lock_and_clear_one_line():
    board = empty_board()
    board[-1] = ["I"] * COLS
    assert full_rows(board) == [ROWS - 1]
    next_board, cleared = clear_rows(board)
    assert cleared == 1
    assert next_board[-1] == [""] * COLS
    assert next_board[0] == [""] * COLS


def test_hard_drop_lands_on_floor():
    board = empty_board()
    row = drop_row(board, "O", 0, 0, 4)
    assert row == ROWS - 2
    locked = lock_piece(board, "O", 0, row, 4)
    assert locked[ROWS - 1][4] == "O"
    assert locked[ROWS - 2][5] == "O"


def test_i_piece_horizontal_width():
    assert max(col for _row, col in cells_of("I", 0)) == 3


def test_cell_from_pixel_maps_window_to_board():
    assert cell_from_pixel(36, 48, 36, 48, 56) == (0, 0)
    assert cell_from_pixel(35, 48, 36, 48, 56) is None
