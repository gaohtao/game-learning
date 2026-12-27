import pygame

from klotski.app import MENU, PAUSED, PLAYING, RECORDS, SELECT, WON, GameApp
from klotski.board import parse_layout
from klotski.session import GameSession

NEAR_WIN = ("1GG2", "A34B", "ACCB", "DCCE", "D..E")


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
        assert "选择开局" in labels
        assert "自动演示" in labels
        assert "广度优先" in labels
        assert "深度优先" in labels
        app.handle_command("algo-bfs")
        assert app.algorithm == "bfs"
        app.handle_command("select")
        assert app.state == SELECT
        app.draw()
        assert any(button.name == "layout-20" for button in app.buttons)
        app.handle_command("layout-3")
        assert app.state == PLAYING
        assert app.session.layout_index == 3
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)


def test_select_piece_and_arrow_move(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app.selected_pid = 9
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
        app.handle_event(event)
        assert app.session.moves == 1
        app.draw()
    finally:
        teardown_app(app)


def test_pause_blocks_move_and_undo(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app.handle_command("pause")
        assert app.state == PAUSED
        app.selected_pid = 9
        app.handle_piece_move("right")
        assert app.session.moves == 0
        app.handle_command("resume")
        app.handle_piece_move("right")
        assert app.session.moves == 1
        app.handle_command("undo")
        assert app.session.moves == 0
    finally:
        teardown_app(app)


def test_auto_demo_solves_near_win(record_path):
    app = make_app(record_path)
    try:
        app.handle_command("start")
        app.session.state = parse_layout("一步过关", NEAR_WIN)
        app.auto_demo = True
        app.ai_path = [(1, "down")]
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
        app.session.state = parse_layout("一步过关", NEAR_WIN)
        app.cached_path = []
        app._refresh_hint()
        assert app.hint_text() == "下一步：曹操向下"
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h)
        app.handle_event(event)
        assert app.hint_text() == ""
        app.handle_event(event)
        assert app.hint_text().startswith("下一步：")
        app.draw()
    finally:
        teardown_app(app)


def test_records_page_and_chinese_caption(record_path):
    app = make_app(record_path)
    try:
        assert pygame.display.get_caption()[0] == "华容道"
        app.handle_command("records")
        assert app.state == RECORDS
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "返回菜单" in labels
    finally:
        teardown_app(app)
