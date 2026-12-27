import pygame

from tetris.app import MENU, OVER, PAUSED, PLAYING, RECORDS, GameApp
from tetris.pieces import CLASSIC, EXTENDED
from tetris.session import GameSession


def make_app(score_path):
    session = GameSession(score_path=score_path, persist=False)
    return GameApp(score_path=score_path, session=session, headless=True)


def teardown_app(app):
    app.quit()
    pygame.quit()


def test_menu_mode_speed_and_start(score_path):
    app = make_app(score_path)
    try:
        assert app.state == MENU
        assert app.window_size == (1600, 1560)
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "自动演示" in labels
        assert "经典款 7 种" in labels
        assert "扩展款 25 种" in labels
        assert "5 档" in labels
        app.handle_command("mode-extended")
        assert app.mode == EXTENDED
        app.handle_command("speed-5")
        assert app.speed == 5
        app.handle_command("start")
        assert app.state == PLAYING
        assert app.session.mode == EXTENDED
        assert app.session.speed == 5
        assert app.window_size[0] >= 1120
        app.draw()
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)


def test_arrow_keys_move_and_pause(score_path):
    app = make_app(score_path)
    try:
        app.handle_command("mode-classic")
        app.handle_command("start")
        col = app.session.col
        event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)
        app.handle_event(event)
        assert app.session.col == col - 1
        app.handle_command("pause")
        assert app.state == PAUSED
        app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
        assert app.session.col == col - 1
        app.handle_command("resume")
        assert app.state == PLAYING
    finally:
        teardown_app(app)


def test_clear_animation_flashes_full_row(score_path):
    app = make_app(score_path)
    try:
        app.handle_command("start")
        app.session.board[-1] = ["I"] * 10
        app.session.clearing_rows = [19]
        app.session.clear_elapsed = 0
        app.draw()
        app.session.tick_clear(400)
        assert app.session.busy_clearing() is False
        assert app.session.lines == 1
    finally:
        teardown_app(app)


def test_auto_demo_places_piece(score_path):
    app = make_app(score_path)
    try:
        app.handle_command("auto")
        assert app.auto_demo is True
        current = app.session.current_id
        for _ in range(16):
            app.session.step_ai()
            if app.session.busy_clearing():
                app.session.finish_clear()
            if app.session.game_over:
                app._enter_over()
            if app.session.current_id != current or app.state == OVER:
                break
        assert app.session.current_id != current or app.state == OVER
        app.draw()
    finally:
        teardown_app(app)


def test_records_page_and_chinese_caption(score_path):
    app = make_app(score_path)
    try:
        assert pygame.display.get_caption()[0] == "俄罗斯方块"
        app.handle_command("records")
        assert app.state == RECORDS
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "返回菜单" in labels
        app.handle_command("mode-classic")
        assert app.mode == CLASSIC
    finally:
        teardown_app(app)
