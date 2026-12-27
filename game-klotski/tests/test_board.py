from klotski.board import (
    apply_move,
    can_move,
    cell_from_pixel,
    is_won,
    parse_layout,
    piece_at,
)
from klotski.layouts import LAYOUT_COUNT, LAYOUTS, RAW_LAYOUTS

NEAR_WIN = ("1GG2", "A34B", "ACCB", "DCCE", "D..E")


def test_parse_classic_opening():
    state = parse_layout("横刀立马", RAW_LAYOUTS[0][1])
    assert state[0] == (0, 1)
    assert piece_at(state, 0, 1) == 1
    assert piece_at(state, 4, 1) == 0
    assert piece_at(state, 4, 2) == 0


def test_twenty_layouts_loaded():
    assert LAYOUT_COUNT == 20
    assert len(LAYOUTS) == 20
    names = [name for name, _state in LAYOUTS]
    assert len(set(names)) == 20
    grids = [lines for _name, lines in RAW_LAYOUTS]
    assert len(set(grids)) == 20
    assert "横刀立马" in names
    assert "插翅难飞" in names


def test_piece_moves_into_empty_cell():
    state = parse_layout("横刀立马", RAW_LAYOUTS[0][1])
    assert can_move(state, 9, "right")
    moved = apply_move(state, 9, "right")
    assert piece_at(moved, 4, 0) == 0
    assert piece_at(moved, 4, 1) == 9


def test_cannot_move_into_occupied_cell():
    state = parse_layout("横刀立马", RAW_LAYOUTS[0][1])
    assert can_move(state, 1, "down") is False


def test_near_win_by_moving_caocao_down():
    state = parse_layout("一步过关", NEAR_WIN)
    assert is_won(state) is False
    moved = apply_move(state, 1, "down")
    assert is_won(moved) is True


def test_cell_from_pixel_maps_window_to_board():
    assert cell_from_pixel(40, 140, 40, 140, 80) == (0, 0)
    assert cell_from_pixel(39, 140, 40, 140, 80) is None
