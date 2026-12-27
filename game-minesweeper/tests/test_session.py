from minesweeper.session import GameSession
from minesweeper.storage import load_records, update_record


def first_sample(candidates, count):
    return list(candidates)[:count]


def test_start_waits_for_first_click(record_path, clock):
    session = GameSession(record_path=record_path, clock=clock, sample=first_sample)
    session.start("small", "low")
    assert session.board.rows == 9
    assert session.board.mine_count == 10
    assert session.board.planted is False
    assert session.elapsed() == 0
    assert session.score == 0


def test_timer_starts_after_first_reveal_and_pauses(record_path, clock):
    session = GameSession(record_path=record_path, clock=clock, sample=first_sample)
    session.start("small", "low")
    session.board.load_mines([(0, 0), (0, 2), (0, 4), (0, 6), (0, 8), (2, 0), (2, 8), (8, 0), (8, 4), (8, 8)])
    session.reveal(4, 4)
    assert session.started is True
    clock.advance(5)
    assert session.elapsed() == 5
    session.pause_clock()
    clock.advance(7)
    assert session.elapsed() == 5
    session.resume_clock()
    clock.advance(2)
    assert session.elapsed() == 7


def test_score_increases_when_safe_cells_open(record_path, clock):
    session = GameSession(record_path=record_path, clock=clock, persist=False)
    session.start("small", "low")
    session.board.load_mines([(0, 0)])
    session.reveal(0, 1)
    assert session.score == 10


def test_win_updates_best_score_and_time(record_path, clock):
    session = GameSession(record_path=record_path, clock=clock, persist=True)
    session.start("small", "low")
    session.board.load_mines([(0, 0)])
    session.reveal(1, 1)
    clock.advance(12)
    for row in range(9):
        for col in range(9):
            if (row, col) != (0, 0) and not session.board.revealed[row][col]:
                session.reveal(row, col)
    assert session.board.won is True
    record = session.current_record()
    assert record["best_score"] == session.score
    assert record["best_time"] == session.elapsed()
    loaded = load_records(record_path)
    assert loaded["small-low"]["best_score"] == session.score


def test_loss_does_not_write_record(record_path, clock):
    session = GameSession(record_path=record_path, clock=clock, persist=True)
    session.start("small", "low")
    session.board.load_mines([(0, 0)])
    session.reveal(0, 0)
    assert session.board.lost is True
    assert session.current_record() == {}


def test_corrupt_record_file(record_path):
    record_path.write_text("{bad", encoding="utf-8")
    assert load_records(record_path) == {}


def test_update_record_keeps_better_values():
    records = {}
    update_record(records, "small", "low", 100, 30)
    update_record(records, "small", "low", 80, 20)
    update_record(records, "small", "low", 120, 40)
    assert records["small-low"]["best_score"] == 120
    assert records["small-low"]["best_time"] == 20
