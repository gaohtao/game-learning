"""pygame-ce 界面：状态机、下落循环、消除动画和中文菜单。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from tetris.board import COLS, ROWS, occupied_cells
from tetris.fonts import find_chinese_font
from tetris.pieces import CLASSIC, EXTENDED, MODE_LABELS, PIECE_COLORS, cells_of, piece_ids
from tetris.session import SPEED_LEVELS, GameSession

FPS = 60
SCALE = 2
AI_STEP_MS = 70
SOFT_DROP_MS = 40


def s(value: int) -> int:
    return value * SCALE


CELL = s(28)
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL
WINDOW_SIZE = (s(560), s(700))
MENU_SIZE = (s(800), s(780))

MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
OVER = "OVER"
RECORDS = "RECORDS"

BG = (28, 32, 42)
PANEL = (42, 48, 62)
BOARD_BG = (18, 20, 28)
GRID = (38, 44, 58)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
HINT = (235, 203, 139)
FLASH = (255, 255, 255)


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
        pygame.display.set_caption("俄罗斯方块")
        self.screen = pygame.display.set_mode(MENU_SIZE)
        self.clock = pygame.time.Clock()
        self.font_path = str(find_chinese_font())
        self.font_title = pygame.font.Font(self.font_path, s(42))
        self.font_large = pygame.font.Font(self.font_path, s(26))
        self.font_mid = pygame.font.Font(self.font_path, s(20))
        self.font_small = pygame.font.Font(self.font_path, s(16))
        self.session = session or GameSession(score_path=score_path)
        self.state = MENU
        self.running = True
        self.headless = headless
        self.buttons: list[Button] = []
        self.mode = CLASSIC
        self.speed = 1
        self.auto_demo = False
        self.origin_x = s(36)
        self.origin_y = s(48)
        self.window_size = MENU_SIZE
        self.last_fall = 0
        self.last_ai = 0
        self.last_soft = 0
        self.soft_held = False
        self.message = ""

    def start_game(self, auto_demo: bool = False) -> None:
        self.session.start(self.mode, self.speed)
        self.state = PLAYING
        self.auto_demo = auto_demo
        self.message = "AI 正在自动演示…" if auto_demo else ""
        now = pygame.time.get_ticks()
        self.last_fall = now
        self.last_ai = now
        self.last_soft = now
        self._set_window(WINDOW_SIZE)
        if auto_demo:
            self.session.prepare_ai()

    def pause(self) -> None:
        if self.state == PLAYING:
            self.state = PAUSED

    def resume(self) -> None:
        if self.state == PAUSED:
            self.state = PLAYING
            now = pygame.time.get_ticks()
            self.last_fall = now
            self.last_ai = now

    def quit(self) -> None:
        self.running = False

    def handle_command(self, command: str) -> None:
        if command.startswith("mode-"):
            self.mode = command.split("-", 1)[1]
            return
        if command.startswith("speed-"):
            self.speed = int(command.split("-", 1)[1])
            return
        if command == "start":
            self.start_game(False)
        elif command == "auto":
            self.start_game(True)
        elif command == "records":
            self.state = RECORDS
            self._set_window(MENU_SIZE)
        elif command == "pause":
            self.pause()
        elif command == "resume":
            self.resume()
        elif command == "restart":
            if self.state != MENU:
                self.start_game(self.auto_demo)
        elif command == "menu":
            self.state = MENU
            self.auto_demo = False
            self.message = ""
            self._set_window(MENU_SIZE)
        elif command == "quit":
            self.quit()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.quit()
            return
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_DOWN:
            self.soft_held = False
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(event.pos)

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        if self.state != PLAYING:
            return
        now = pygame.time.get_ticks()
        dt = self.clock.get_time()
        if self.session.busy_clearing():
            self.session.tick_clear(dt if dt > 0 else 16)
            if self.session.game_over:
                self._enter_over()
            elif self.auto_demo and not self.session.busy_clearing():
                self.session.prepare_ai()
            return
        if self.auto_demo:
            if now - self.last_ai >= AI_STEP_MS:
                self.last_ai = now
                self.session.step_ai()
                self._check_over()
            return
        if self.soft_held and now - self.last_soft >= SOFT_DROP_MS:
            self.last_soft = now
            self.session.soft_drop()
            self.last_fall = now
            self._check_over()
            return
        if now - self.last_fall >= self.session.fall_interval():
            self.last_fall = now
            self.session.tick_gravity()
            self._check_over()

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        elif self.state == RECORDS:
            self._draw_records()
        else:
            self._draw_play()
            if self.state == PAUSED:
                self._draw_overlay(
                    "已暂停",
                    [("resume", "继续游戏"), ("restart", "重新开始"), ("menu", "返回菜单"), ("quit", "退出")],
                )
            elif self.state == OVER:
                extra = f"分数 {self.session.score}    消行 {self.session.lines}"
                self._draw_overlay("游戏结束", [("restart", "重新开始"), ("menu", "返回菜单")], extra=extra)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _handle_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            if self.state == PLAYING:
                self.pause()
            elif self.state == PAUSED:
                self.resume()
            elif self.state == MENU:
                self.quit()
            elif self.state in (OVER, RECORDS):
                self.handle_command("menu")
            return
        if key == pygame.K_p:
            if self.state == PLAYING:
                self.pause()
            elif self.state == PAUSED:
                self.resume()
            return
        if key == pygame.K_r:
            self.handle_command("restart")
            return
        if self.state != PLAYING or self.auto_demo:
            return
        if key == pygame.K_LEFT:
            self.session.move(-1)
        elif key == pygame.K_RIGHT:
            self.session.move(1)
        elif key in (pygame.K_UP, pygame.K_x):
            self.session.rotate(1)
        elif key == pygame.K_z:
            self.session.rotate(-1)
        elif key == pygame.K_DOWN:
            self.soft_held = True
            self.session.soft_drop()
            self._check_over()
        elif key == pygame.K_SPACE:
            self.session.hard_drop()
            self._check_over()
        elif key == pygame.K_c:
            self.session.hold()
            self._check_over()

    def _handle_click(self, pos: tuple[int, int]) -> None:
        for button in self.buttons:
            if button.rect.collidepoint(pos):
                self.handle_command(button.name)
                return

    def _check_over(self) -> None:
        if self.session.game_over:
            self._enter_over()

    def _enter_over(self) -> None:
        self.state = OVER
        self.message = "自动演示结束" if self.auto_demo else "游戏结束"

    def _draw_menu(self) -> None:
        self._blit_center("俄罗斯方块", self.font_title, TEXT, s(56))
        self._blit_center("移动并旋转方块，填满一行即可消除", self.font_mid, TEXT, s(108))
        self._blit_center("模式", self.font_small, TEXT, s(156))
        self._draw_choice_row(
            [("mode-classic", "经典款 7 种", self.mode == CLASSIC), ("mode-extended", "扩展款 25 种", self.mode == EXTENDED)],
            s(176),
        )
        self._blit_center("速度", self.font_small, TEXT, s(246))
        speed_items = [(f"speed-{level}", f"{level} 档", self.speed == level) for level in SPEED_LEVELS]
        self._draw_choice_row(speed_items, s(266), width=s(88))
        button_x = (self.window_size[0] - s(220)) // 2
        self._add_button("start", "开始游戏", pygame.Rect(button_x, s(340), s(220), s(46)))
        self._add_button("auto", "自动演示", pygame.Rect(button_x, s(398), s(220), s(46)))
        self._add_button("records", "查看记录", pygame.Rect(button_x, s(456), s(220), s(46)))
        self._add_button("quit", "退出", pygame.Rect(button_x, s(514), s(220), s(46)))
        self._blit_center("方向键移动    上/X旋转    Z反转    空格硬降    C暂存", self.font_small, TEXT, s(590))
        self._blit_center("界面按 2 倍分辨率绘制", self.font_small, TEXT, s(626))

    def _draw_choice_row(self, items: list[tuple[str, str, bool]], top: int, width: int | None = None) -> None:
        button_w = width or s(180)
        gap = s(16)
        total = len(items) * button_w + (len(items) - 1) * gap
        left = (self.window_size[0] - total) // 2
        for index, (name, label, active) in enumerate(items):
            rect = pygame.Rect(left + index * (button_w + gap), top, button_w, s(42))
            color = BUTTON_ACTIVE if active else BUTTON
            pygame.draw.rect(self.screen, color, rect, border_radius=s(6))
            text = self.font_mid.render(label, True, TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))
            self.buttons.append(Button(name, label, rect))

    def _draw_records(self) -> None:
        self._blit_center("最高分记录", self.font_title, TEXT, s(80))
        classic = self.session.best_scores.get(CLASSIC, 0)
        extended = self.session.best_scores.get(EXTENDED, 0)
        self._blit_center(f"经典款    {classic}", self.font_large, TEXT, s(220))
        self._blit_center(f"扩展款    {extended}", self.font_large, TEXT, s(280))
        self._add_button("menu", "返回菜单", pygame.Rect((self.window_size[0] - s(200)) // 2, s(400), s(200), s(46)))

    def _draw_play(self) -> None:
        board_rect = pygame.Rect(self.origin_x, self.origin_y, BOARD_W, BOARD_H)
        pygame.draw.rect(self.screen, BOARD_BG, board_rect)
        flash = self.session.busy_clearing() and (self.session.clear_elapsed // 80) % 2 == 0
        for row in range(ROWS):
            for col in range(COLS):
                rect = pygame.Rect(self.origin_x + col * CELL, self.origin_y + row * CELL, CELL - s(1), CELL - s(1))
                pygame.draw.rect(self.screen, GRID, rect, width=1)
                piece_id = self.session.board[row][col]
                if not piece_id:
                    continue
                color = FLASH if flash and row in self.session.clearing_rows else PIECE_COLORS[piece_id]
                pygame.draw.rect(self.screen, color, rect.inflate(-s(2), -s(2)), border_radius=s(3))
        if self.session.current_id and not self.session.busy_clearing():
            ghost_row = self.session.ghost_row()
            self._draw_piece(self.session.current_id, self.session.rotation, ghost_row, self.session.col, ghost=True)
            self._draw_piece(
                self.session.current_id,
                self.session.rotation,
                self.session.row,
                self.session.col,
            )
        panel_x = self.origin_x + BOARD_W + s(28)
        self._draw_panel(panel_x)
        footer = "自动演示中，P暂停   R重开" if self.auto_demo else "P暂停   R重开   C暂存   空格硬降"
        text = self.font_small.render(self.message or footer, True, HINT if self.message else TEXT)
        self.screen.blit(text, (self.origin_x, self.origin_y + BOARD_H + s(12)))

    def _draw_piece(self, piece_id: str, rotation: int, row: int, col: int, ghost: bool = False) -> None:
        color = PIECE_COLORS[piece_id]
        for cell_row, cell_col in occupied_cells(piece_id, rotation, row, col):
            if cell_row < 0:
                continue
            rect = pygame.Rect(
                self.origin_x + cell_col * CELL,
                self.origin_y + cell_row * CELL,
                CELL - s(1),
                CELL - s(1),
            )
            if ghost:
                pygame.draw.rect(self.screen, color, rect.inflate(-s(4), -s(4)), width=s(2), border_radius=s(3))
            else:
                pygame.draw.rect(self.screen, color, rect.inflate(-s(2), -s(2)), border_radius=s(3))

    def _draw_panel(self, x: int) -> None:
        info = [
            f"模式  {MODE_LABELS[self.session.mode]}",
            f"速度  {self.session.speed} 档",
            f"分数  {self.session.score}",
            f"最高  {self.session.best_score()}",
            f"消行  {self.session.lines}",
            f"方块  {len(piece_ids(self.session.mode))} 种",
        ]
        y = self.origin_y
        for line in info:
            text = self.font_small.render(line, True, TEXT)
            self.screen.blit(text, (x, y))
            y += s(28)
        y += s(8)
        self.screen.blit(self.font_small.render("下一个", True, TEXT), (x, y))
        self._draw_preview(self.session.next_id, x, y + s(28))
        y += s(140)
        self.screen.blit(self.font_small.render("暂存", True, TEXT), (x, y))
        if self.session.hold_id:
            self._draw_preview(self.session.hold_id, x, y + s(28))
        y = self.window_size[1] - s(150)
        self._add_button("pause", "暂停", pygame.Rect(x, y, s(140), s(36)))
        self._add_button("restart", "重开", pygame.Rect(x, y + s(44), s(140), s(36)))
        self._add_button("menu", "菜单", pygame.Rect(x, y + s(88), s(140), s(36)))

    def _draw_preview(self, piece_id: str, x: int, y: int) -> None:
        cells = cells_of(piece_id, 0)
        color = PIECE_COLORS[piece_id]
        size = s(16)
        for row, col in cells:
            rect = pygame.Rect(x + col * size, y + row * size, size - s(2), size - s(2))
            pygame.draw.rect(self.screen, color, rect, border_radius=s(2))

    def _draw_overlay(self, title: str, actions: list[tuple[str, str]], extra: str = "") -> None:
        veil = pygame.Surface(self.window_size, pygame.SRCALPHA)
        veil.fill((18, 20, 28, 190))
        self.screen.blit(veil, (0, 0))
        panel_height = s(110) + len(actions) * s(52) + (s(28) if extra else 0)
        panel_width = min(s(420), self.window_size[0] - s(40))
        panel = pygame.Rect((self.window_size[0] - panel_width) // 2, s(180), panel_width, panel_height)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=s(10))
        self._blit_center(title, self.font_large, TEXT, s(220))
        if extra:
            self._blit_center(extra, self.font_small, TEXT, s(258))
        top = s(290) if extra else s(270)
        for index, (name, label) in enumerate(actions):
            self._add_button(
                name,
                label,
                pygame.Rect(self.window_size[0] // 2 - s(110), top + index * s(52), s(220), s(42)),
            )

    def _add_button(self, name: str, label: str, rect: pygame.Rect) -> None:
        pygame.draw.rect(self.screen, BUTTON, rect, border_radius=s(6))
        text = self.font_mid.render(label, True, TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))
        self.buttons.append(Button(name, label, rect))

    def _blit_center(self, text: str, font: pygame.font.Font, color: tuple[int, int, int], y: int) -> None:
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(self.window_size[0] // 2, y)))

    def _set_window(self, size: tuple[int, int]) -> None:
        self.window_size = size
        self.screen = pygame.display.set_mode(size)
