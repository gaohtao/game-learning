from gomoku.board import BLACK, WHITE, new_board, place, winner_at


def test_horizontal_five_wins():
    board = new_board()
    for col in range(5):
        place(board, 7, col, BLACK)
    assert winner_at(board, 7, 4) == BLACK


def test_diagonal_five_wins():
    board = new_board()
    for i in range(5):
        place(board, i, i, WHITE)
    assert winner_at(board, 4, 4) == WHITE


def test_four_is_not_win():
    board = new_board()
    for col in range(4):
        place(board, 3, col, BLACK)
    assert winner_at(board, 3, 3) == 0


def test_cannot_place_on_occupied_cell():
    board = new_board()
    assert place(board, 1, 1, BLACK)
    assert place(board, 1, 1, WHITE) is False
