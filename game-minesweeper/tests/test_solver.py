from minesweeper.board import Board
from minesweeper.session import GameSession
from minesweeper.solver import choose_action


def view_from_board(board: Board) -> dict:
    return {
        "rows": board.rows,
        "cols": board.cols,
        "mine_count": board.mine_count,
        "revealed": [row[:] for row in board.revealed],
        "flagged": [row[:] for row in board.flagged],
        "counts": board.visible_counts(),
        "started": board.planted,
        "won": board.won,
        "lost": board.lost,
    }


def test_opening_suggests_center():
    action = choose_action(
        {
            "rows": 9,
            "cols": 9,
            "mine_count": 10,
            "revealed": [[False] * 9 for _ in range(9)],
            "flagged": [[False] * 9 for _ in range(9)],
            "counts": [[None] * 9 for _ in range(9)],
            "started": False,
            "won": False,
            "lost": False,
        }
    )
    assert action is not None
    assert action.kind == "reveal"
    assert (action.row, action.col) == (4, 4)


def test_flags_last_hidden_neighbor():
    board = Board(3, 3, 1)
    board.load_mines([(0, 0)])
    for row, col in ((0, 1), (0, 2), (1, 0), (1, 1), (1, 2)):
        board.revealed[row][col] = True
    action = choose_action(view_from_board(board))
    assert action is not None
    assert action.kind == "flag"
    assert (action.row, action.col) == (0, 0)


def test_reveals_when_flags_satisfy_number():
    board = Board(3, 3, 1)
    board.load_mines([(0, 0)])
    board.reveal(0, 1)
    board.toggle_flag(0, 0)
    action = choose_action(view_from_board(board))
    assert action is not None
    assert action.kind == "reveal"
    assert board.mines[action.row][action.col] is False


def test_visible_view_does_not_expose_mines(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start("small", "low")
    session.board.load_mines(
        [(0, 0), (0, 2), (0, 4), (0, 6), (0, 8), (2, 0), (2, 8), (8, 0), (8, 4), (8, 8)]
    )
    session.reveal(5, 5)
    view = session.visible_view()
    assert "mines" not in view
    action = choose_action(view)
    assert action is not None
