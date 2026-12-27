"""pygame-ce 界面：人机对弈和自动对弈。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from gomoku.board import BLACK, SIZE, WHITE
from gomoku.fonts import find_chinese_font
from gomoku.session import GameSession

FPS = 60
SCALE = 2
CELL = 32
MARGIN = 36


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))
PLAY_SIZE = (s(MARGIN * 2 + CELL * (SIZE - 1) + 40), s(MARGIN * 2 + CELL * (SIZE - 1) + 80))

MENU = "MENU"
PLAYING = "PLAYING"

BG = (28, 32, 42)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
BOARD = (214, 176, 110)
LINE = (70, 48, 28)


@dataclass
class Button:
    name: str
    label: str
    rect: pygame.Rect


class GameApp:
    def __init__(
        self,
        record_path: Path | None = None,
        session: GameSession | None = None,
        headless: bool = False,
    ) -> None:
        pygame.init()
        pygame.display.set_caption("五子棋")
        self.screen = pygame.display.set_mode(MENU_SIZE)
        self.clock = pygame.time.Clock()
        font_path = str(find_chinese_font())
        self.font_title = pygame.font.Font(font_path, s(42))
        self.font_large = pygame.font.Font(font_path, s(26))
        self.font_mid = pygame.font.Font(font_path, s(20))
        self.font_small = pygame.font.Font(font_path, s(16))
        self.session = session or GameSession(record_path=record_path)
        self.state = MENU
        self.running = True
        self.headless = headless
        self.buttons: list[Button] = []
        self.mode = "1.0"
        self.window_size = MENU_SIZE
        self.ai_timer = 0

    def start_game(self) -> None:
        self.session.start(self.mode)
        self.state = PLAYING
        self.ai_timer = 18
        self._set_window(PLAY_SIZE)

    def quit(self) -> None:
        self.running = False

    def handle_command(self, command: str) -> None:
        if command.startswith("mode-"):
            self.mode = command.split("-", 1)[1]
            return
        if command == "start":
            self.start_game()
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
            if event.key == pygame.K_r:
                self.handle_command("restart")
            elif event.key == pygame.K_ESCAPE:
                if self.state == MENU:
                    self.quit()
                else:
                    self.handle_command("menu")
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.rect.collidepoint(event.pos):
                    self.handle_command(button.name)
                    return
            if self.state == PLAYING and self.session.mode == "1.0" and not self.session.over:
                cell = self._cell_at(event.pos)
                if cell and self.session.play(*cell):
                    self.ai_timer = 16

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        if self.state != PLAYING or self.session.over:
            return
        need_ai = self.session.mode == "2.0" or self.session.current == WHITE
        if need_ai:
            self.ai_timer -= 1
            if self.ai_timer <= 0:
                self.session.computer_move()
                self.ai_timer = 18

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        else:
            self._draw_play()
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _draw_menu(self) -> None:
        self._center("五子棋", self.font_title, s(56))
        self._center("黑棋先行，先连成五子者获胜", self.font_mid, s(108))
        self._choice_row(
            [("mode-1.0", "1.0 人机对战", self.mode == "1.0"), ("mode-2.0", "2.0 自动对弈", self.mode == "2.0")],
            s(170),
        )
        x = (self.window_size[0] - s(220)) // 2
        self._button("start", "开始游戏", pygame.Rect(x, s(250), s(220), s(46)))
        self._button("quit", "退出", pygame.Rect(x, s(308), s(220), s(46)))
        self._center(f"黑棋胜场 {self.session.wins}", self.font_small, s(400))
        self._center("界面按 2 倍分辨率绘制", self.font_small, s(470))

    def _draw_play(self) -> None:
        board_px = CELL * (SIZE - 1)
        pygame.draw.rect(
            self.screen,
            BOARD,
            pygame.Rect(s(MARGIN - 20), s(MARGIN - 20), s(board_px + 40), s(board_px + 40)),
        )
        for i in range(SIZE):
            start = (s(MARGIN), s(MARGIN + i * CELL))
            end = (s(MARGIN + board_px), s(MARGIN + i * CELL))
            pygame.draw.line(self.screen, LINE, start, end, s(1))
            start = (s(MARGIN + i * CELL), s(MARGIN))
            end = (s(MARGIN + i * CELL), s(MARGIN + board_px))
            pygame.draw.line(self.screen, LINE, start, end, s(1))
        for row in range(SIZE):
            for col in range(SIZE):
                stone = self.session.board[row][col]
                if stone == 0:
                    continue
                center = (s(MARGIN + col * CELL), s(MARGIN + row * CELL))
                color = (24, 24, 28) if stone == BLACK else (240, 240, 236)
                pygame.draw.circle(self.screen, color, center, s(13))
        if self.session.last_move:
            row, col = self.session.last_move
            center = (s(MARGIN + col * CELL), s(MARGIN + row * CELL))
            pygame.draw.circle(self.screen, (220, 70, 70), center, s(4))
        hud = f"{self.session.mode}    {self.session.message}    黑棋胜场 {self.session.wins}"
        self.screen.blit(self.font_small.render(hud, True, TEXT), (s(16), self.window_size[1] - s(36)))
        self._button("restart", "重开", pygame.Rect(self.window_size[0] - s(180), self.window_size[1] - s(42), s(70), s(28)))
        self._button("menu", "菜单", pygame.Rect(self.window_size[0] - s(96), self.window_size[1] - s(42), s(70), s(28)))

    def _cell_at(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        x = pos[0] / SCALE
        y = pos[1] / SCALE
        col = round((x - MARGIN) / CELL)
        row = round((y - MARGIN) / CELL)
        if 0 <= row < SIZE and 0 <= col < SIZE:
            cx = MARGIN + col * CELL
            cy = MARGIN + row * CELL
            if abs(x - cx) <= CELL * 0.45 and abs(y - cy) <= CELL * 0.45:
                return row, col
        return None

    def _choice_row(self, items, top: int) -> None:
        width, gap = s(220), s(16)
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
