import pygame

from minesweeper.app import MENU, OVER, PAUSED, PLAYING, RECORDS, WON, GameApp
from minesweeper.session import GameSession


def first_sample(candidates, count):
    return list(candidates)[:count]


def make_app(record_path, clock=None):
    session = GameSession(record_path=record_path, clock=clock, sample=first_sample, persist=False)
    app = GameApp(record_path=record_path, session=session, headless=True)
    return app


def teardown_app(app):
    app.quit()
    pygame.quit()


def test_menu_select_start_and_quit(record_path):
    app = make_app(record_path)
    try:
        assert app.state == MENU
        assert app.window_size == (1520, 1360)
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "自动演示" in labels
        app.handle_command("size-medium")
        app.handle_command("diff-high")
        app.handle_command("start")
        assert app.state == PLAYING
        assert app.session.board.rows == 16
        assert app.session.board.mine_count == 54
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)


def test_pause_blocks_reveal_and_resume(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app.session.board.load_mines([(0, 0)])
        app.handle_command("pause")
        assert app.state == PAUSED
        app.handle_reveal(4, 4)
        assert app.session.board.revealed[4][4] is False
        app.handle_command("resume")
        app.handle_reveal(4, 4)
        assert app.session.board.revealed[4][4] is True
    finally:
        teardown_app(app)


def test_board_resolution_is_doubled(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        assert app.cell == 72
        app.handle_command("menu")
        app.handle_command("size-medium")
        app.handle_command("start")
        assert app.cell == 60
        app.handle_command("menu")
        app.handle_command("size-large")
        app.handle_command("start")
        assert app.cell == 48
        app.draw()
    finally:
        teardown_app(app)


def test_left_and_right_click_mapping(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app.session.board.load_mines([(0, 0)])
        x = app.origin_x + 2
        y = app.origin_y + 2
        app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=3))
        assert app.session.board.flagged[0][0] is True
        app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=3))
        app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=1))
        assert app.session.board.lost is True
        assert app.state == OVER
    finally:
        teardown_app(app)


def test_win_overlay(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app.session.board.load_mines([(0, 0)])
        app.handle_reveal(8, 8)
        for row in range(9):
            for col in range(9):
                if (row, col) != (0, 0):
                    app.session.reveal(row, col)
        app._after_board_change()
        assert app.session.board.won is True
        assert app.state == WON
    finally:
        teardown_app(app)


def test_auto_demo_thinks_and_moves(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("auto")
        assert app.auto_demo is True
        app.handle_reveal(0, 0)
        assert app.session.board.planted is False
        app.last_ai_tick = -1000
        app._update_auto_demo()
        assert app.session.board.planted is True
        assert "AI 决定" in app.ai_status
        app.handle_command("pause")
        planted = app.session.board.revealed_safe_count()
        app.last_ai_tick = -1000
        app._update_auto_demo()
        assert app.session.board.revealed_safe_count() == planted
    finally:
        teardown_app(app)


def test_player_sees_next_step_hint(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app._refresh_hint()
        assert app.hint_text().startswith("下一步：")
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h)
        app.handle_event(event)
        assert app.hint_enabled is False
        assert app.hint_text() == ""
        app.handle_event(event)
        assert app.hint_enabled is True
        app.draw()
    finally:
        teardown_app(app)


def test_records_page_and_chinese_caption(record_path):
    app = make_app(record_path)
    try:
        assert pygame.display.get_caption()[0] == "扫雷"
        app.handle_command("records")
        assert app.state == RECORDS
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "返回菜单" in labels
        app.handle_command("menu")
        app.handle_command("start")
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "暂停" in labels
        assert "提示" in labels
    finally:
        teardown_app(app)
