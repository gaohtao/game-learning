from tetris.ai import choose_placement, evaluate
from tetris.board import COLS, clear_rows, empty_board, fits
from tetris.pieces import CLASSIC, piece_ids


def test_ai_returns_fitting_placement():
    board = empty_board()
    placement = choose_placement(board, "T")
    assert placement is not None
    rotation, col = placement
    assert fits(board, "T", rotation, 0, col)


def test_ai_prefers_clearing_a_line():
    board = empty_board()
    board[-1] = ["I"] * COLS
    board[-1][0] = ""
    board[-1][1] = ""
    board[-1][2] = ""
    board[-1][3] = ""
    placement = choose_placement(board, "I")
    assert placement is not None
    rotation, col = placement
    # 横放 I 可以补上底部缺口。
    assert rotation in (0, 2)
    assert col == 0


def test_evaluate_rewards_lines_and_penalizes_holes():
    empty = empty_board()
    filled = empty_board()
    filled[-1] = ["O"] * COLS
    cleared, lines = clear_rows(filled)
    holey = empty_board()
    holey[-1][0] = "O"
    holey[-2][0] = ""
    holey[-3][0] = "O"
    assert evaluate(cleared, lines) > evaluate(empty, 0)
    assert evaluate(holey, 0) < evaluate(empty, 0)


def test_ai_works_for_every_classic_piece():
    board = empty_board()
    for piece_id in piece_ids(CLASSIC):
        assert choose_placement(board, piece_id) is not None
