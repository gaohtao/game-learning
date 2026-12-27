from game2048.board import (
    empty_board,
    has_move,
    has_won,
    move,
    slide_line_left,
    spawn_tile,
)


def test_slide_line_merge_once():
    line, score = slide_line_left([2, 2, 2, 0])
    assert line == [4, 2, 0, 0]
    assert score == 4


def test_slide_line_double_merge():
    line, score = slide_line_left([2, 2, 2, 2])
    assert line == [4, 4, 0, 0]
    assert score == 8


def test_move_left_and_right():
    board = [
        [2, 0, 2, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    left, score, changed = move(board, "left")
    assert changed
    assert left[0] == [4, 0, 0, 0]
    assert score == 4

    right, score, changed = move(board, "right")
    assert changed
    assert right[0] == [0, 0, 0, 4]
    assert score == 4


def test_move_up_and_down():
    board = [
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [2, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    up, score, changed = move(board, "up")
    assert changed
    assert [up[r][0] for r in range(4)] == [4, 0, 0, 0]
    assert score == 4

    down, score, changed = move(board, "down")
    assert changed
    assert [down[r][0] for r in range(4)] == [0, 0, 0, 4]


def test_invalid_move_does_not_change():
    board = [
        [2, 4, 8, 16],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    new_board, score, changed = move(board, "left")
    assert not changed
    assert score == 0
    assert new_board == board


def test_spawn_places_two_or_four():
    board = empty_board()
    spawned = spawn_tile(board, choice=lambda cells: cells[0], random_fn=lambda: 0.0)
    assert spawned == (0, 0, 2)
    spawned = spawn_tile(board, choice=lambda cells: cells[0], random_fn=lambda: 0.95)
    assert spawned[2] == 4


def test_win_and_lose_detection():
    win_board = empty_board()
    win_board[0][0] = 2048
    assert has_won(win_board)

    stuck = [
        [2, 4, 2, 4],
        [4, 2, 4, 2],
        [2, 4, 2, 4],
        [4, 2, 4, 2],
    ]
    assert not has_move(stuck)

    mergeable = [
        [2, 4, 2, 4],
        [4, 2, 4, 2],
        [2, 4, 2, 4],
        [4, 2, 4, 4],
    ]
    assert has_move(mergeable)
