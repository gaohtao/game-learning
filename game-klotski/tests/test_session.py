from klotski.board import parse_layout
from klotski.session import GameSession
from klotski.storage import load_records

NEAR_WIN = ("1GG2", "A34B", "ACCB", "DCCE", "D..E")


def test_start_resets_layout(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start(1)
    assert session.moves == 0
    assert session.layout_name == "横刀立马"
    assert not session.can_undo()


def test_move_and_undo(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start(1)
    assert session.move(9, "right")
    assert session.moves == 1
    assert session.won is False
    assert session.undo()
    assert session.moves == 0
    assert session.state == session.start_state


def test_invalid_move_does_not_count(record_path):
    session = GameSession(record_path=record_path, persist=False)
    session.start(1)
    assert session.move(1, "down") is False
    assert session.moves == 0
    assert not session.can_undo()


def test_win_updates_best_record(record_path):
    session = GameSession(record_path=record_path, persist=True)
    session.start(1)
    session.state = parse_layout("一步过关", NEAR_WIN)
    session.start_state = session.state
    assert session.move(1, "down")
    assert session.won is True
    saved = load_records(record_path)
    assert saved["1"]["best_moves"] == 1
    assert saved["1"]["cleared"] is True
