from thunder.app import MENU, PLAYING, GameApp
from thunder.session import GameSession


def make_app(record_path):
    session = GameSession(record_path=record_path, persist=False)
    return GameApp(record_path=record_path, session=session, headless=True)


def teardown_app(app):
    app.quit()
    import pygame

    pygame.quit()


def test_menu_start_and_toggle_auto(record_path):
    app = make_app(record_path)
    try:
        import pygame

        assert app.state == MENU
        assert app.window_size == (1600, 1560)
        assert pygame.display.get_caption()[0] == "雷霆战机"
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "2.0 自动" in labels
        app.handle_command("mode-2.0")
        app.handle_command("start")
        assert app.state == PLAYING
        assert app.session.auto is True
        app.draw()
        app.handle_command("auto")
        assert app.session.auto is False
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)
