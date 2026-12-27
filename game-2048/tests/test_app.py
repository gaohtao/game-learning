import pygame

from game2048.app import MENU, OVER, PAUSED, PLAYING, WON, GameApp
from game2048.board import max_tile
from game2048.session import GameSession


def first_cell(cells):
    return cells[0]


def always_two():
    return 0.0


def make_app(score_path, board=None):
    session = GameSession(score_path=score_path, choice=first_cell, random_fn=always_two)
    app = GameApp(score_path=score_path, session=session, headless=True)
    if board is not None:
        session.board = board
        session.score = 0
        session.history = []
        app.state = PLAYING
    return app


def teardown_app(app):
    app.quit()
    pygame.quit()


def test_menu_start_and_quit(score_path):
    app = make_app(score_path)
    try:
        assert app.state == MENU
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "自动演示" in labels
        app.handle_command("start")
        assert app.state == PLAYING
        nonempty = sum(1 for row in app.session.board for value in row if value)
        assert nonempty == 2
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)


def test_auto_demo_thinks_and_moves(score_path):
    app = make_app(score_path)
    try:
        app.handle_command("auto")
        assert app.state == PLAYING
        assert app.auto_demo is True
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)
        before = [row[:] for row in app.session.board]
        app.handle_event(event)
        assert app.session.board == before
        app.ai_thinking = True
        app.last_ai_tick = -1000
        app._update_auto_demo()
        assert app.session.history
        assert "AI 决定向" in app.ai_status
        app.handle_command("pause")
        assert app.state == PAUSED
        history_size = len(app.session.history)
        app.last_ai_tick = -1000
        app._update_auto_demo()
        assert len(app.session.history) == history_size
    finally:
        teardown_app(app)


def test_auto_demo_stops_at_2048(score_path):
    board = [
        [1024, 1024, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    app = make_app(score_path, board)
    try:
        app.auto_demo = True
        app.handle_move("left")
        assert max_tile(app.session.board) >= 2048
        assert app.state == OVER
        assert "2048" in app.message
    finally:
        teardown_app(app)


def test_pause_blocks_move_and_resume(score_path):
    board = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    app = make_app(score_path, board)
    try:
        app.handle_command("pause")
        assert app.state == PAUSED
        app.draw()
        assert "悔棋" in [button.label for button in app.buttons]
        app.handle_move("left")
        assert app.session.board[0][0] == 2
        app.handle_command("resume")
        assert app.state == PLAYING
        app.handle_move("left")
        assert app.session.score == 4
    finally:
        teardown_app(app)


def test_arrow_keys_move_tiles(score_path):
    board = [
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [2, 0, 0, 2],
    ]
    app = make_app(score_path, board)
    try:
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)
        app.handle_event(event)
        assert app.session.score == 4
    finally:
        teardown_app(app)


def test_undo_and_restart(score_path):
    board = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    app = make_app(score_path, board)
    try:
        app.handle_move("left")
        assert app.session.score == 4
        app.handle_command("undo")
        assert app.session.score == 0
        assert app.session.board[0] == [2, 0, 0, 2]
        app.session.best_score = 50
        app.handle_command("restart")
        assert app.state == PLAYING
        assert app.session.score == 0
        assert app.session.best_score == 50
    finally:
        teardown_app(app)


def test_win_prompt_and_continue(score_path):
    board = [
        [1024, 1024, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    app = make_app(score_path, board)
    try:
        app.handle_move("left")
        assert app.state == WON
        app.handle_move("right")
        assert app.state == WON
        app.handle_command("continue")
        assert app.state == PLAYING
        assert app.session.continued is True
        assert app.hint_text().startswith("下一步：向")
    finally:
        teardown_app(app)


def test_manual_end_and_lose(score_path):
    app = make_app(
        score_path,
        [
            [2, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
    )
    try:
        app.handle_command("end")
        assert app.state == OVER
    finally:
        teardown_app(app)

    stuck = [
        [2, 4, 2, 4],
        [4, 2, 4, 2],
        [2, 4, 2, 8],
        [4, 2, 4, 2],
    ]
    app = make_app(score_path, stuck)
    try:
        # 先做一次有效移动：右下角无法，改用可合并的相邻？此盘无空且仅? 
        # 该盘右下是 2，与左侧 4、上方 4 都不同。构造一次必然失败的移动后检查。
        app.session.board = [
            [2, 4, 2, 4],
            [4, 2, 4, 2],
            [2, 4, 2, 4],
            [4, 2, 4, 2],
        ]
        app.handle_move("left")
        assert app.state == OVER
    finally:
        teardown_app(app)


def test_player_sees_next_step_hint(score_path):
    board = [
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    app = make_app(score_path, board)
    try:
        app.auto_demo = False
        app.hint_enabled = True
        app._refresh_hint()
        assert app.hint_direction in ("left", "right", "up", "down")
        assert app.hint_text().startswith("下一步：向")
        suggested = app.hint_direction
        app.handle_move(suggested)
        assert app.session.history
        assert app.hint_direction in ("left", "right", "up", "down")
        app.handle_command("undo")
        assert app.session.board[0] == [2, 0, 0, 2]
        assert app.hint_text().startswith("下一步：向")
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h)
        app.handle_event(event)
        assert app.hint_enabled is False
        assert app.hint_text() == ""
        app.handle_event(event)
        assert app.hint_enabled is True
        assert app.hint_text().startswith("下一步：向")
        app.auto_demo = True
        assert app.hint_text() == ""
        app.auto_demo = False
        app.draw()
    finally:
        teardown_app(app)


def test_chinese_caption_and_draw(score_path):
    app = make_app(score_path)
    try:
        assert pygame.display.get_caption()[0] == "2048"
        app.draw()
        app.handle_command("start")
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "暂停" in labels
        assert "悔棋" in labels
    finally:
        teardown_app(app)
