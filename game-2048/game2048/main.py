"""程序入口。"""

from game2048.app import GameApp


def main() -> None:
    app = GameApp()
    app.run()


if __name__ == "__main__":
    main()
