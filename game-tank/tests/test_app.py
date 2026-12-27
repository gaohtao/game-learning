from tank.app import MENU, PLAYING, SELECT, GameApp
from tank.session import GameSession


def make_app(record_path):
    session = GameSession(record_path=record_path, persist=False)
    return GameApp(record_path=record_path, session=session, headless=True)


def teardown_app(app):
    app.quit()
    import pygame

    pygame.quit()


def test_menu_mode_select_and_start(record_path):
    app = make_app(record_path)
    try:
        assert app.state == MENU
        assert app.window_size == (1600, 1560)
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "1.0 手动" in labels
        assert "3.0 A* 寻敌" in labels
        app.handle_command("mode-3.0")
        assert app.mode == "3.0"
        app.handle_command("select")
        assert app.state == SELECT
        app.draw()
        assert any(button.name == "level-10" for button in app.buttons)
        app.handle_command("level-2")
        assert app.state == PLAYING
        assert app.session.level_index == 2
        app.draw()
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)


def test_pause_and_chinese_caption(record_path):
    app = make_app(record_path)
    try:
        import pygame

        assert pygame.display.get_caption()[0] == "坦克大战"
        app.handle_command("start")
        app.handle_command("pause")
        assert app.state == "PAUSED"
        app.draw()
        app.handle_command("resume")
        assert app.state == PLAYING
    finally:
        teardown_app(app)
