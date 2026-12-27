"""pygame-ce 界面：彩色蛇身、手动转向和自动运行。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from snake.board import COLS, ROWS
from snake.fonts import find_chinese_font
from snake.session import GameSession

FPS = 60
SCALE = 2
CELL = 24


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))
PLAY_SIZE = (s(COLS * CELL), s(ROWS * CELL + 48))

MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
OVER = "OVER"

BG = (28, 32, 42)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
GRID = (42, 48, 62)
FOOD = (240, 90, 90)
COLORS = (
    (80, 200, 255),
    (80, 220, 140),
    (240, 210, 80),
    (240, 150, 80),
    (220, 110, 200),
    (160, 140, 240),
)

KEY_DIR = {
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_w: "up",
    pygame.K_s: "down",
    pygame.K_a: "left",
    pygame.K_d: "right",
}


@dataclass
class Button:
    name: str
    label: str
    rect: pygame.Rect


class GameApp:
    def __init__(
        self,
        score_path: Path | None = None,
        session: GameSession | None = None,
        headless: bool = False,
    ) -> None:
        pygame.init()
        pygame.display.set_caption("贪吃蛇")
        self.screen = pygame.display.set_mode(MENU_SIZE)
        self.clock = pygame.time.Clock()
        font_path = str(find_chinese_font())
        self.font_title = pygame.font.Font(font_path, s(42))
        self.font_large = pygame.font.Font(font_path, s(26))
        self.font_mid = pygame.font.Font(font_path, s(20))
        self.font_small = pygame.font.Font(font_path, s(16))
        self.session = session or GameSession(score_path=score_path)
        self.state = MENU
        self.running = True
        self.headless = headless
        self.buttons: list[Button] = []
        self.mode = "1.0"
        self.window_size = MENU_SIZE

    def start_game(self) -> None:
        self.session.start(self.mode)
        self.state = PLAYING
        self._set_window(PLAY_SIZE)

    def quit(self) -> None:
        self.running = False

    def handle_command(self, command: str) -> None:
        if command.startswith("mode-"):
            self.mode = command.split("-", 1)[1]
            return
        if command == "start":
            self.start_game()
        elif command == "pause":
            if self.state == PLAYING:
                self.state = PAUSED
        elif command == "resume":
            if self.state == PAUSED:
                self.state = PLAYING
        elif command == "restart":
            if self.state != MENU:
                self.start_game()
        elif command == "menu":
            self.state = MENU
            self._set_window(MENU_SIZE)
        elif command == "quit":
            self.quit()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.quit()
            return
        if event.type == pygame.KEYDOWN:
            if event.key in KEY_DIR and self.state == PLAYING:
                self.session.turn(KEY_DIR[event.key])
            elif event.key == pygame.K_p:
                self.handle_command("pause" if self.state == PLAYING else "resume")
            elif event.key == pygame.K_r:
                self.handle_command("restart")
            elif event.key == pygame.K_ESCAPE:
                if self.state == PLAYING:
                    self.handle_command("pause")
                elif self.state == MENU:
                    self.quit()
                else:
                    self.handle_command("menu")
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.rect.collidepoint(event.pos):
                    self.handle_command(button.name)
                    return

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        if self.state == PLAYING:
            self.session.tick()
            if not self.session.game.alive:
                self.state = OVER

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        else:
            self._draw_play()
            if self.state == PAUSED:
                self._center("已暂停", self.font_large, s(180))
                self._button("resume", "继续", pygame.Rect(self.window_size[0] // 2 - s(110), s(230), s(220), s(42)))
                self._button("menu", "菜单", pygame.Rect(self.window_size[0] // 2 - s(110), s(282), s(220), s(42)))
            elif self.state == OVER:
                self._center("撞到了", self.font_large, s(180))
                self._button("restart", "重新开始", pygame.Rect(self.window_size[0] // 2 - s(110), s(230), s(220), s(42)))
                self._button("menu", "菜单", pygame.Rect(self.window_size[0] // 2 - s(110), s(282), s(220), s(42)))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _draw_menu(self) -> None:
        self._center("贪吃蛇", self.font_title, s(56))
        self._center("彩色蛇身，吃到食物就会变长", self.font_mid, s(108))
        self._choice_row(
            [("mode-1.0", "1.0 手动", self.mode == "1.0"), ("mode-2.0", "2.0 自动", self.mode == "2.0")],
            s(170),
        )
        x = (self.window_size[0] - s(220)) // 2
        self._button("start", "开始游戏", pygame.Rect(x, s(250), s(220), s(46)))
        self._button("quit", "退出", pygame.Rect(x, s(308), s(220), s(46)))
        self._center(f"最高分 {self.session.best_score}", self.font_small, s(400))
        self._center("方向键或 WASD 转向    P 暂停    R 重开", self.font_small, s(470))
        self._center("界面按 2 倍分辨率绘制", self.font_small, s(506))

    def _draw_play(self) -> None:
        game = self.session.game
        board_h = s(ROWS * CELL)
        pygame.draw.rect(self.screen, GRID, pygame.Rect(0, 0, self.window_size[0], board_h))
        for y in range(ROWS):
            for x in range(COLS):
                rect = pygame.Rect(s(x * CELL), s(y * CELL), s(CELL), s(CELL))
                pygame.draw.rect(self.screen, (36, 42, 56), rect, width=1)
        if game.food != (-1, -1):
            fx, fy = game.food
            pygame.draw.rect(
                self.screen,
                FOOD,
                pygame.Rect(s(fx * CELL + 3), s(fy * CELL + 3), s(CELL - 6), s(CELL - 6)),
                border_radius=s(4),
            )
        for index, (x, y) in enumerate(game.body):
            color = COLORS[index % len(COLORS)]
            pygame.draw.rect(
                self.screen,
                color,
                pygame.Rect(s(x * CELL + 2), s(y * CELL + 2), s(CELL - 4), s(CELL - 4)),
                border_radius=s(4),
            )
        hud = f"{self.session.mode}    分数 {game.score}    长度 {len(game.body)}    最高 {self.session.best_score}"
        self.screen.blit(self.font_small.render(hud, True, TEXT), (s(12), board_h + s(12)))

    def _choice_row(self, items, top: int) -> None:
        width, gap = s(200), s(16)
        total = len(items) * width + (len(items) - 1) * gap
        left = (self.window_size[0] - total) // 2
        for index, (name, label, active) in enumerate(items):
            rect = pygame.Rect(left + index * (width + gap), top, width, s(42))
            pygame.draw.rect(self.screen, BUTTON_ACTIVE if active else BUTTON, rect, border_radius=s(6))
            text = self.font_mid.render(label, True, TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))
            self.buttons.append(Button(name, label, rect))

    def _button(self, name: str, label: str, rect: pygame.Rect) -> None:
        pygame.draw.rect(self.screen, BUTTON, rect, border_radius=s(6))
        text = self.font_small.render(label, True, TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))
        self.buttons.append(Button(name, label, rect))

    def _center(self, text: str, font: pygame.font.Font, y: int) -> None:
        surface = font.render(text, True, TEXT)
        self.screen.blit(surface, surface.get_rect(center=(self.window_size[0] // 2, y)))

    def _set_window(self, size: tuple[int, int]) -> None:
        self.window_size = size
        self.screen = pygame.display.set_mode(size)
