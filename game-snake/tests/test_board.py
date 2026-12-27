from collections import deque
from random import Random

from snake.board import COLS, ROWS, new_game, step, turn


def test_move_forward_keeps_length():
    game = new_game(Random(1))
    length = len(game.body)
    head = game.head()
    step(game)
    assert game.alive
    assert len(game.body) == length
    assert game.head() == (head[0] + 1, head[1])
    assert game.body[-1] != head


def test_eat_food_grows_and_scores():
    game = new_game(Random(1))
    hx, hy = game.head()
    game.food = (hx + 1, hy)
    length = len(game.body)
    step(game)
    assert game.grown
    assert len(game.body) == length + 1
    assert game.score == 10


def test_cannot_reverse_into_self():
    game = new_game(Random(1))
    turn(game, "left")
    assert game.pending == "right"
    step(game)
    assert game.alive


def test_wall_collision_kills():
    game = new_game(Random(1))
    game.body = deque([(COLS - 1, 0), (COLS - 2, 0), (COLS - 3, 0)])
    game.direction = "right"
    game.pending = "right"
    step(game)
    assert game.alive is False


def test_food_never_spawns_on_snake():
    game = new_game(Random(2))
    for _ in range(20):
        assert game.food not in game.body
        game.food = (game.head()[0] + 1, game.head()[1]) if game.head()[0] + 1 < COLS else game.food
        if game.food == (game.head()[0] + 1, game.head()[1]):
            step(game)
        else:
            break
    assert 0 <= game.food[0] < COLS
    assert 0 <= game.food[1] < ROWS
