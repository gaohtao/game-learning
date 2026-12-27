from game2048.session import GameSession
from game2048.storage import load_best_score, save_best_score


def first_cell(cells):
    return cells[0]


def always_two():
    return 0.0


def test_start_places_two_tiles(score_path):
    session = GameSession(score_path=score_path, choice=first_cell, random_fn=always_two)
    session.start()
    values = [value for row in session.board for value in row if value]
    assert len(values) == 2
    assert session.score == 0
    assert not session.can_undo()


def test_valid_move_adds_history_and_spawns(score_path):
    session = GameSession(score_path=score_path, choice=first_cell, random_fn=always_two)
    session.board = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    moved = session.move("left")
    assert moved
    assert session.score == 4
    assert session.can_undo()
    nonempty = sum(1 for row in session.board for value in row if value)
    assert nonempty == 2  # 合并后剩 1 块，再生成 1 块


def test_invalid_move_does_not_record_history(score_path):
    session = GameSession(score_path=score_path, choice=first_cell, random_fn=always_two)
    session.board = [
        [2, 4, 8, 16],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    before = [row[:] for row in session.board]
    assert session.move("left") is False
    assert session.board == before
    assert not session.can_undo()


def test_undo_restores_previous_state(score_path):
    session = GameSession(score_path=score_path, choice=first_cell, random_fn=always_two)
    session.board = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    session.move("left")
    assert session.undo()
    assert session.board[0] == [2, 0, 0, 2]
    assert session.score == 0
    assert not session.can_undo()


def test_best_score_persists(score_path):
    save_best_score(128, score_path)
    assert load_best_score(score_path) == 128
    session = GameSession(score_path=score_path, choice=first_cell, random_fn=always_two)
    session.board = [
        [64, 64, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    session.move("left")
    assert session.score == 128
    assert session.best_score == 128
    again = GameSession(score_path=score_path)
    assert again.best_score == 128


def test_corrupt_best_score_file(score_path):
    score_path.write_text("{bad", encoding="utf-8")
    assert load_best_score(score_path) == 0
