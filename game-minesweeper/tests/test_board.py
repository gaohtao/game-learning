from minesweeper.board import (
    Board,
    cell_from_pixel,
    mine_count_for,
    neighbors,
)


def first_sample(candidates, count):
    return list(candidates)[:count]


def test_nine_combinations_match_spec():
    expected = {
        ("small", "low"): 10,
        ("small", "medium"): 13,
        ("small", "high"): 17,
        ("medium", "low"): 31,
        ("medium", "medium"): 40,
        ("medium", "high"): 54,
        ("large", "low"): 58,
        ("large", "medium"): 77,
        ("large", "high"): 99,
    }
    for key, mines in expected.items():
        assert mine_count_for(*key) == mines


def test_neighbor_mapping_counts_corners_and_edges():
    assert len(neighbors(9, 9, 0, 0)) == 3
    assert len(neighbors(9, 9, 0, 4)) == 5
    assert len(neighbors(9, 9, 4, 4)) == 8


def test_counts_match_adjacent_mines():
    board = Board(3, 3, 1)
    board.load_mines([(0, 0)])
    assert board.counts[0][1] == 1
    assert board.counts[1][1] == 1
    assert board.counts[2][2] == 0
    assert board.counts[0][0] == -1


def test_first_click_avoids_neighborhood():
    board = Board(9, 9, 10)
    board.plant_mines(4, 4, sample=first_sample)
    assert board.mines[4][4] is False
    for row, col in neighbors(9, 9, 4, 4):
        assert board.mines[row][col] is False
    planted = sum(1 for row in board.mines for cell in row if cell)
    assert planted == 10


def test_reveal_number_opens_only_that_cell():
    board = Board(3, 3, 1)
    board.load_mines([(0, 0)])
    opened = board.reveal(0, 1)
    assert opened == [(0, 1)]
    assert board.revealed[0][1] is True
    assert board.revealed[2][2] is False


def test_reveal_blank_recursively_opens_region():
    board = Board(4, 4, 1)
    board.load_mines([(0, 0)])
    opened = board.reveal(3, 3)
    assert (3, 3) in opened
    assert (0, 1) in opened
    assert board.revealed[0][0] is False
    assert board.revealed[1][1] is True


def test_flag_toggle_and_cannot_reveal_flagged():
    board = Board(3, 3, 1)
    board.load_mines([(2, 2)])
    assert board.toggle_flag(0, 0) is True
    assert board.flagged[0][0] is True
    assert board.reveal(0, 0) == []
    assert board.toggle_flag(0, 0) is True
    assert board.flagged[0][0] is False


def test_reveal_mine_loses_and_shows_mines():
    board = Board(3, 3, 1)
    board.load_mines([(1, 1)])
    board.reveal(1, 1)
    assert board.lost is True
    assert board.revealed[1][1] is True


def test_win_when_all_safe_cells_opened():
    board = Board(2, 2, 1)
    board.load_mines([(0, 0)])
    board.reveal(0, 1)
    board.reveal(1, 0)
    board.reveal(1, 1)
    assert board.won is True
    assert board.flagged[0][0] is True


def test_chord_opens_remaining_neighbors():
    board = Board(3, 3, 1)
    board.load_mines([(0, 0)])
    board.reveal(1, 1)
    board.toggle_flag(0, 0)
    opened = board.chord(1, 1)
    assert opened
    assert board.won is True


def test_cell_from_pixel_maps_window_to_board():
    assert cell_from_pixel(24, 120, 24, 120, 32, 9, 9) == (0, 0)
    assert cell_from_pixel(24 + 32 * 3 + 1, 120 + 32 * 2 + 1, 24, 120, 32, 9, 9) == (2, 3)
    assert cell_from_pixel(10, 10, 24, 120, 32, 9, 9) is None
