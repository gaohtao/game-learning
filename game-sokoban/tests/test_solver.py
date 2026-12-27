from sokoban.board import try_move
from sokoban.levels import LEVELS
from sokoban.solver import choose_move, solve


def test_solver_finds_shortest_first_level():
    path = solve(LEVELS[0])
    assert path == ["right"]


def test_choose_move_returns_legal_direction():
    level = LEVELS[3]
    direction = choose_move(level, level.player, level.boxes)
    assert direction in ("up", "down", "left", "right")
    assert try_move(level, level.player, level.boxes, direction) is not None


def test_all_twenty_levels_are_solvable():
    for index, level in enumerate(LEVELS, 1):
        path = solve(level)
        assert path is not None, f"第 {index} 关无解: {level.name}"
        player, boxes = level.player, level.boxes
        for direction in path:
            moved = try_move(level, player, boxes, direction)
            assert moved is not None
            player, boxes, _pushed = moved
        assert boxes == level.targets
