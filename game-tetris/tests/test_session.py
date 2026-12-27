from random import Random

from tetris.board import COLS, ROWS
from tetris.pieces import CLASSIC, EXTENDED
from tetris.session import SPEED_MS, GameSession
from tetris.storage import load_best_scores


def test_start_spawns_piece(score_path):
    session = GameSession(score_path=score_path, persist=False, rng=Random(1))
    session.start(CLASSIC, 3)
    assert session.current_id in {"I", "O", "T", "S", "Z", "J", "L"}
    assert session.next_id
    assert session.speed == 3
    assert session.fall_interval() == SPEED_MS[3]
    assert session.game_over is False


def test_five_speed_levels(score_path):
    session = GameSession(score_path=score_path, persist=False)
    for speed in (1, 2, 3, 4, 5):
        session.start(CLASSIC, speed)
        assert session.fall_interval() == SPEED_MS[speed]
    assert SPEED_MS[1] > SPEED_MS[5]


def test_move_rotate_and_hard_drop(score_path):
    session = GameSession(score_path=score_path, persist=False, rng=Random(2))
    session.start(CLASSIC, 1)
    session.current_id = "T"
    session.rotation = 0
    session.row = 0
    session.col = 3
    assert session.move(-1)
    assert session.col == 2
    assert session.rotate(1)
    session.hard_drop()
    assert any(cell == "T" for row in session.board for cell in row)


def test_line_clear_animation_then_score(score_path):
    session = GameSession(score_path=score_path, persist=True, rng=Random(3))
    session.start(CLASSIC, 2)
    session.board[-1] = ["J"] * COLS
    session.board[-1][4] = ""
    session.board[-1][5] = ""
    session.current_id = "O"
    session.rotation = 0
    session.row = ROWS - 2
    session.col = 4
    session.hard_drop()
    assert session.busy_clearing()
    assert session.clearing_rows == [ROWS - 1]
    session.finish_clear()
    assert session.lines == 1
    assert session.score >= 200
    saved = load_best_scores(score_path)
    assert saved[CLASSIC] == session.score


def test_extended_mode_can_spawn_pentomino(score_path):
    session = GameSession(score_path=score_path, persist=False, rng=Random(4))
    session.start(EXTENDED, 1)
    seen = {session.current_id, session.next_id}
    for _ in range(30):
        session.hard_drop()
        if session.busy_clearing():
            session.finish_clear()
        if session.game_over:
            break
        seen.add(session.current_id)
    assert any(piece_id not in {"I", "O", "T", "S", "Z", "J", "L"} for piece_id in seen)


def test_ai_step_locks_piece(score_path):
    session = GameSession(score_path=score_path, persist=False, rng=Random(5))
    session.start(CLASSIC, 1)
    current = session.current_id
    for _ in range(12):
        session.step_ai()
        if session.busy_clearing():
            session.finish_clear()
        if session.current_id != current or session.game_over:
            break
    assert session.current_id != current or session.game_over
