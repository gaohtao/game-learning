from fishing.app import MENU, PLAYING, GameApp
from fishing.session import GameSession


def make_app(score_path):
    session = GameSession(score_path=score_path, persist=False)
    return GameApp(score_path=score_path, session=session, headless=True)


def teardown_app(app):
    app.quit()
    import pygame

    pygame.quit()


def test_menu_background_and_start(score_path):
    app = make_app(score_path)
    try:
        import pygame

        assert app.state == MENU
        assert app.window_size == (1600, 1560)
        assert pygame.display.get_caption()[0] == "捕鱼大作战"
        app.draw()
        labels = [button.label for button in app.buttons]
        assert "开始游戏" in labels
        assert "更换背景" in labels
        assert "2.0 自动捕鱼" in labels
        app.handle_command("bg")
        assert app.bg_index == 1
        app.handle_command("mode-2.0")
        app.handle_command("start")
        assert app.state == PLAYING
        app.draw()
        app.handle_command("quit")
        assert app.running is False
    finally:
        teardown_app(app)
