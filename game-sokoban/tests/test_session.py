from sokoban.session import GameSession
from sokoban.storage import load_records


def test_start_resets_level(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start(1)
    assert session.moves == 0
    assert session.pushes == 0
    assert session.player == session.level.player
    assert not session.can_undo()


def test_move_and_undo(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start(1)
    assert session.move("right")
    assert session.moves == 1
    assert session.pushes == 1
    assert session.won is True
    session.start(2)
    assert session.move("right")
    assert session.won is False
    assert session.undo()
    assert session.moves == 0
    assert session.player == session.level.player


def test_invalid_move_does_not_count(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start(1)
    assert session.move("left") is False
    assert session.moves == 0
    assert not session.can_undo()


def test_win_updates_best_record(record_path):
    session = GameSession(record_path=record_path, persist=True)
    session.start(1)
    session.move("right")
    record = session.current_record()
    assert record["cleared"] is True
    assert record["best_moves"] == 1
    assert record["best_pushes"] == 1
    loaded = load_records(record_path)
    assert loaded["1"]["best_moves"] == 1


def test_corrupt_record_file(record_path):
    record_path.write_text("{bad", encoding="utf-8")
    assert load_records(record_path) == {}
