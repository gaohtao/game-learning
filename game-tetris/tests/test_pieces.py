from tetris.pieces import (
    CLASSIC,
    EXTENDED,
    PENTOMINO_SHAPES,
    ROTATIONS,
    BagRandomizer,
    cells_of,
    piece_ids,
    unique_rotations,
)


def test_classic_has_seven_pieces():
    ids = piece_ids(CLASSIC)
    assert len(ids) == 7
    assert set(ids) == {"I", "O", "T", "S", "Z", "J", "L"}


def test_extended_has_twenty_five_pieces():
    ids = piece_ids(EXTENDED)
    assert len(PENTOMINO_SHAPES) == 18
    assert len(ids) == 25
    assert len(set(ids)) == 25
    for piece_id in PENTOMINO_SHAPES:
        assert len(PENTOMINO_SHAPES[piece_id]) == 5


def test_o_piece_has_one_rotation():
    assert len(ROTATIONS["O"]) == 1
    assert unique_rotations(((0, 0), (0, 1), (1, 0), (1, 1))) == (((0, 0), (0, 1), (1, 0), (1, 1)),)


def test_t_piece_rotates_four_times_back():
    start = cells_of("T", 0)
    assert cells_of("T", 4) == start
    assert len(ROTATIONS["T"]) == 4


def test_bag_contains_each_classic_piece_once():
    bag = BagRandomizer(CLASSIC)
    drawn = [bag.next_id() for _ in range(7)]
    assert sorted(drawn) == sorted(piece_ids(CLASSIC))
