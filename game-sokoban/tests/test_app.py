import pygame

from sokoban.app import MENU, PAUSED, PLAYING, RECORDS, SELECT, WON, GameApp
from sokoban.session import GameSession


def make_app(record_path):
    session = GameSession(record_path=record_path, persist=False)
    return GameApp(record_path=record_path, session=session, headless=True)


def teardown_app(app):
    app.quit()
    pygame.quit()


def test_menu_start_select_and_quit(record_path):
    app = make_app(record_path)
    try:
        assert app.state == MENU
        assert app.window_size == (1600, 1560)
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "选择关卡" in labels
        assert "自动演示" in labels
        app.handle_command("select")
        assert app.state == SELECT
        app.draw()
        assert any(button.name == "level-20" for button in app.buttons)
        app.handle_command("level-3")
        assert app.state == PLAYING
        assert app.session.level_index == 3
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)


def test_arrow_keys_move_and_win(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
        app.handle_event(event)
        assert app.session.won is True
        assert app.state == WON
        app.draw()
    finally:
        teardown_app(app)


def test_pause_blocks_move_and_undo(record_path):
    app = make_app(record_path)
    try:
        app.level_index = 2
        app.handle_command("start")
        app.handle_command("pause")
        assert app.state == PAUSED
        app.handle_move("right")
        assert app.session.moves == 0
        app.handle_command("resume")
        app.handle_move("right")
        assert app.session.moves == 1
        app.handle_command("undo")
        assert app.session.moves == 0
    finally:
        teardown_app(app)


def test_auto_demo_solves_first_level(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("auto")
        assert app.auto_demo is True
        app.handle_move("right")
        assert app.session.moves == 0
        app.last_ai_tick = -1000
        app._update_auto_demo()
        assert app.session.won is True
        assert app.state == WON
        assert "自动演示完成" in app.message
    finally:
        teardown_app(app)


def test_player_sees_next_step_hint(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app._refresh_hint()
        assert app.hint_text() == "下一步：向右"
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h)
        app.handle_event(event)
        assert app.hint_text() == ""
        app.handle_event(event)
        assert app.hint_text().startswith("下一步：向")
        app.draw()
    finally:
        teardown_app(app)


def test_records_page_and_chinese_caption(record_path):
    app = make_app(record_path)
    try:
        assert pygame.display.get_caption()[0] == "推箱子"
        app.handle_command("records")
        assert app.state == RECORDS
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "返回菜单" in labels
    finally:
        teardown_app(app)
