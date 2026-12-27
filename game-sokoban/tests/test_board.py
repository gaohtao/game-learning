from sokoban.board import cell_from_pixel, is_won, parse_level, try_move
from sokoban.levels import LEVEL_COUNT, LEVELS


def test_parse_level_symbols():
    level = parse_level(
        "demo",
        (
            "#####",
            "#@$.#",
            "#####",
        ),
    )
    assert level.player == (1, 1)
    assert level.boxes == frozenset({(1, 2)})
    assert level.targets == frozenset({(1, 3)})


def test_push_box_onto_target():
    level = LEVELS[0]
    moved = try_move(level, level.player, level.boxes, "right")
    assert moved is not None
    player, boxes, pushed = moved
    assert pushed is True
    assert player == (1, 2)
    assert is_won(level, boxes)


def test_cannot_push_into_wall():
    level = parse_level("wall", ("#####", "#@$.#", "#####"))
    first = try_move(level, level.player, level.boxes, "right")
    assert first is not None
    player, boxes, _pushed = first
    assert try_move(level, player, boxes, "right") is None


def test_cannot_push_two_boxes():
    level = parse_level("two", ("#######", "#@$$..#", "#######"))
    assert try_move(level, level.player, level.boxes, "right") is None


def test_twenty_levels_loaded():
    assert LEVEL_COUNT == 20
    assert len(LEVELS) == 20
    names = [level.name for level in LEVELS]
    assert len(set(names)) == 20


def test_cell_from_pixel_maps_window_to_board():
    assert cell_from_pixel(40, 140, 40, 140, 80, 5, 5) == (0, 0)
    assert cell_from_pixel(40 + 80 * 2 + 1, 140 + 80 + 1, 40, 140, 80, 5, 5) == (1, 2)
    assert cell_from_pixel(10, 10, 40, 140, 80, 5, 5) is None
