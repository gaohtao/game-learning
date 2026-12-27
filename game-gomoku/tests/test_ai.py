from gomoku.ai import choose_move
from gomoku.board import BLACK, WHITE, new_board, place
from gomoku.session import GameSession


def test_ai_takes_winning_move():
    board = new_board()
    for col in range(4):
        place(board, 7, col, WHITE)
    row, col = choose_move(board, WHITE)
    assert (row, col) == (7, 4)


def test_ai_blocks_opponent_win():
    board = new_board()
    for col in range(4):
        place(board, 5, col, BLACK)
    row, col = choose_move(board, WHITE)
    assert (row, col) == (5, 4)


def test_auto_game_progresses(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start("2.0")
    session.computer_move()
    session.computer_move()
    assert session.last_move is not None
    assert session.over is False
