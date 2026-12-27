import random

from game2048.ai import GOAL_TILE, available_moves, choose_move
from game2048.board import max_tile, move
from game2048.session import GameSession


def test_choose_move_returns_legal_direction():
    board = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    direction = choose_move(board, depth=2)
    assert direction in available_moves(board)
    _next_board, _gained, changed = move(board, direction)
    assert changed


def test_choose_move_prefers_immediate_merge_to_2048():
    board = [
        [1024, 1024, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [2, 0, 0, 0],
    ]
    direction = choose_move(board, depth=2)
    next_board, _gained, changed = move(board, direction)
    assert changed
    assert max_tile(next_board) >= GOAL_TILE


def test_ai_can_reach_2048_in_a_full_game():
    rng = random.Random(1001)
    session = GameSession(
        persist_best=False,
        choice=rng.choice,
        random_fn=rng.random,
    )
    session.start()
    for _step in range(2000):
        if max_tile(session.board) >= GOAL_TILE:
            break
        direction = choose_move(session.board)
        if direction is None:
            break
        session.move(direction)
    assert max_tile(session.board) >= GOAL_TILE
