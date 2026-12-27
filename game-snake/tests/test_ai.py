from random import Random

from snake.ai import choose_direction, path_to_cell
from snake.board import new_game, step, turn
from snake.session import GameSession


def test_bfs_finds_path_to_food():
    game = new_game(Random(1))
    path = path_to_cell(game, game.food, ignore_tail=True)
    assert path
    assert path[-1] == game.food


def test_auto_mode_survives_several_steps(score_path):
    session = GameSession(score_path=score_path, persist=False, rng=Random(4))
    session.start("2.0")
    for _ in range(40):
        session.step_once()
        if not session.game.alive:
            break
    assert session.game.alive
    assert session.game.score >= 0


def test_choose_direction_is_legal():
    game = new_game(Random(3))
    direction = choose_direction(game)
    assert direction in ("up", "down", "left", "right")
    turn(game, direction)
    step(game)
    assert game.alive
