"""pygame-ce 界面：状态机、事件处理和中文菜单。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from sokoban.board import DIRECTION_LABELS, cell_from_pixel
from sokoban.fonts import find_chinese_font
from sokoban.levels import LEVEL_COUNT, LEVELS
from sokoban.session import GameSession
from sokoban.solver import choose_move, solve

FPS = 60
SCALE = 2
AUTO_STEP_MS = 280


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))

MENU = "MENU"
SELECT = "SELECT"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
WON = "WON"
RECORDS = "RECORDS"

BG = (46, 52, 64)
PANEL = (59, 66, 82)
WALL = (76, 86, 106)
FLOOR = (216, 222, 233)
TARGET = (235, 203, 139)
BOX = (208, 135, 72)
BOX_DONE = (163, 190, 140)
PLAYER = (94, 129, 172)
TEXT = (236, 239, 244)
TEXT_DARK = (46, 52, 64)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
HINT = (235, 203, 139)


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
        pygame.display.set_caption("推箱子")
        self.screen = pygame.display.set_mode(MENU_SIZE)
        self.clock = pygame.time.Clock()
        self.font_path = str(find_chinese_font())
        self.font_title = pygame.font.Font(self.font_path, s(42))
        self.font_large = pygame.font.Font(self.font_path, s(26))
        self.font_mid = pygame.font.Font(self.font_path, s(20))
        self.font_small = pygame.font.Font(self.font_path, s(16))
        self.session = session or GameSession(record_path=record_path)
        self.state = MENU
        self.running = True
        self.headless = headless
        self.message = ""
        self.buttons: list[Button] = []
        self.level_index = 1
        self.auto_demo = False
        self.ai_status = ""
        self.ai_path: list[str] = []
        self.last_ai_tick = 0
        self.hint_enabled = True
        self.hint_direction: str | None = None
        self.origin_x = s(40)
        self.origin_y = s(140)
        self.cell = s(40)
        self.window_size = MENU_SIZE

    def start_game(self, auto_demo: bool = False) -> None:
        self.session.start(self.level_index)
        self.state = PLAYING
        self.message = ""
        self.auto_demo = auto_demo
        self.ai_path = solve(self.session.level) or [] if auto_demo else []
        self.ai_status = "AI 正在按最短路径演示…" if auto_demo else ""
        self.last_ai_tick = pygame.time.get_ticks()
        self._resize_for_board()
        self._refresh_hint()

    def pause(self) -> None:
        if self.state == PLAYING:
            self.state = PAUSED

    def resume(self) -> None:
        if self.state == PAUSED:
            self.state = PLAYING
            self._refresh_hint()

    def quit(self) -> None:
        self.running = False

    def handle_command(self, command: str) -> None:
        if command.startswith("level-"):
            self.level_index = int(command.split("-", 1)[1])
            self.start_game(auto_demo=False)
            return
        if command == "start":
            self.start_game(auto_demo=False)
        elif command == "auto":
            self.start_game(auto_demo=True)
        elif command == "select":
            self.state = SELECT
            self._set_window(MENU_SIZE)
        elif command == "records":
            self.state = RECORDS
            self._set_window(MENU_SIZE)
        elif command == "pause":
            self.pause()
        elif command == "resume":
            self.resume()
        elif command == "quit":
            self.quit()
        elif command == "restart":
            if self.state != MENU:
                self.start_game(auto_demo=self.auto_demo)
        elif command == "undo":
            if self.state in (PLAYING, PAUSED) and not self.auto_demo:
                self.session.undo()
                self._refresh_hint()
        elif command == "next":
            if self.session.has_next_level():
                self.level_index = self.session.level_index + 1
                self.start_game(auto_demo=self.auto_demo)
        elif command == "menu":
            self.state = MENU
            self.message = ""
            self.auto_demo = False
            self.ai_status = ""
            self.ai_path = []
            self.hint_direction = None
            self._set_window(MENU_SIZE)
        elif command == "hint":
            if not self.auto_demo and self.state == PLAYING:
                self.hint_enabled = not self.hint_enabled
                self._refresh_hint()

    def handle_move(self, direction: str) -> None:
        if self.state != PLAYING or self.auto_demo:
            return
        if self.session.move(direction):
            self._after_move()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.quit()
            return
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._handle_click(event.pos)

    def _handle_key(self, key: int) -> None:
        mapping = {
            pygame.K_UP: "up",
            pygame.K_DOWN: "down",
            pygame.K_LEFT: "left",
            pygame.K_RIGHT: "right",
        }
        if key in mapping:
            self.handle_move(mapping[key])
            return
        if key == pygame.K_p:
            if self.state == PLAYING:
                self.pause()
            elif self.state == PAUSED:
                self.resume()
            return
        if key == pygame.K_u:
            self.handle_command("undo")
            return
        if key == pygame.K_r:
            self.handle_command("restart")
            return
        if key == pygame.K_h:
            self.handle_command("hint")
            return
        if key == pygame.K_n and self.state == WON:
            self.handle_command("next")
            return
        if key == pygame.K_ESCAPE:
            if self.state == PLAYING:
                self.pause()
            elif self.state == PAUSED:
                self.resume()
            elif self.state == MENU:
                self.quit()
            elif self.state in (WON, SELECT, RECORDS):
                self.handle_command("menu")

    def _handle_click(self, pos: tuple[int, int]) -> None:
        for button in self.buttons:
            if button.rect.collidepoint(pos):
                self.handle_command(button.name)
                return

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        self._update_auto_demo()

    def _update_auto_demo(self) -> None:
        if not self.auto_demo or self.state != PLAYING:
            return
        now = pygame.time.get_ticks()
        if now - self.last_ai_tick < AUTO_STEP_MS:
            return
        self.last_ai_tick = now
        if not self.ai_path:
            direction = choose_move(self.session.level, self.session.player, self.session.boxes)
            if direction is None:
                self.ai_status = "自动演示结束：当前局面没有找到通路"
                return
        else:
            direction = self.ai_path.pop(0)
        self.ai_status = f"AI 决定向{DIRECTION_LABELS[direction]}走"
        self.session.move(direction)
        self._after_move()

    def _after_move(self) -> None:
        if self.session.won:
            self.state = WON
            self.message = "自动演示完成：本关通过" if self.auto_demo else "本关通过"
            return
        if self.state == PLAYING:
            self._refresh_hint()

    def _refresh_hint(self) -> None:
        if self.auto_demo or not self.hint_enabled or self.state not in (PLAYING, PAUSED):
            self.hint_direction = None
            return
        self.hint_direction = choose_move(self.session.level, self.session.player, self.session.boxes)

    def hint_text(self) -> str:
        if self.auto_demo or not self.hint_enabled or self.state != PLAYING:
            return ""
        if not self.hint_direction:
            return "下一步：暂无建议"
        return f"下一步：向{DIRECTION_LABELS[self.hint_direction]}"

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        elif self.state == SELECT:
            self._draw_select()
        elif self.state == RECORDS:
            self._draw_records()
        else:
            self._draw_header()
            self._draw_board()
            if self.state == PLAYING:
                self._draw_footer()
                status = self.ai_status if self.auto_demo else self.hint_text()
                if status:
                    hint = self.font_small.render(status, True, HINT)
                    self.screen.blit(hint, hint.get_rect(center=(self.window_size[0] // 2, s(108))))
            if self.state == PAUSED:
                self._draw_overlay(
                    "已暂停",
                    [("resume", "继续游戏"), ("undo", "悔棋"), ("restart", "重新开始"), ("menu", "返回菜单"), ("quit", "退出")],
                )
            elif self.state == WON:
                actions = [("restart", "重新开始"), ("menu", "返回菜单")]
                if self.session.has_next_level():
                    actions.insert(0, ("next", "下一关"))
                extra = f"步数 {self.session.moves}    推动 {self.session.pushes}"
                self._draw_overlay(self.message or "本关通过", actions, extra=extra)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _draw_menu(self) -> None:
        self._blit_center("推箱子", self.font_title, TEXT, s(70))
        self._blit_center("把箱子推到目标点", self.font_mid, TEXT, s(120))
        self._blit_center(
            f"当前关卡 {self.level_index}  {LEVELS[self.level_index - 1].name}    已通关 {self.session.cleared_count()}/{LEVEL_COUNT}",
            self.font_small,
            TEXT,
            s(168),
        )
        button_x = (self.window_size[0] - s(220)) // 2
        self._add_button("start", "开始游戏", pygame.Rect(button_x, s(220), s(220), s(48)))
        self._add_button("select", "选择关卡", pygame.Rect(button_x, s(284), s(220), s(48)))
        self._add_button("auto", "自动演示", pygame.Rect(button_x, s(348), s(220), s(48)))
        self._add_button("records", "查看记录", pygame.Rect(button_x, s(412), s(220), s(48)))
        self._add_button("quit", "退出", pygame.Rect(button_x, s(476), s(220), s(48)))
        self._blit_center("方向键移动    U悔棋    R重开    H提示", self.font_small, TEXT, s(560))
        self._blit_center("界面按 2 倍分辨率绘制", self.font_small, TEXT, s(596))

    def _draw_select(self) -> None:
        self._blit_center("选择关卡", self.font_title, TEXT, s(56))
        cols = 5
        width, height, gap = s(130), s(70), s(16)
        total = cols * width + (cols - 1) * gap
        left = (self.window_size[0] - total) // 2
        top = s(120)
        for index in range(1, LEVEL_COUNT + 1):
            row, col = divmod(index - 1, cols)
            rect = pygame.Rect(left + col * (width + gap), top + row * (height + gap), width, height)
            cleared = self.session.records.get(str(index), {}).get("cleared")
            color = BUTTON_ACTIVE if cleared else BUTTON
            pygame.draw.rect(self.screen, color, rect, border_radius=s(6))
            label = self.font_mid.render(f"{index}", True, TEXT)
            name = self.font_small.render(LEVELS[index - 1].name, True, TEXT)
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.centery - s(12))))
            self.screen.blit(name, name.get_rect(center=(rect.centerx, rect.centery + s(14))))
            self.buttons.append(Button(f"level-{index}", str(index), rect))
        self._add_button("menu", "返回菜单", pygame.Rect((self.window_size[0] - s(200)) // 2, s(640), s(200), s(46)))

    def _draw_records(self) -> None:
        self._blit_center("通关记录", self.font_title, TEXT, s(50))
        y = s(110)
        header = self.font_small.render("关卡                  最少步数        最少推动", True, TEXT)
        self.screen.blit(header, header.get_rect(center=(self.window_size[0] // 2, y)))
        y += s(32)
        for index in range(1, LEVEL_COUNT + 1):
            record = self.session.records.get(str(index), {})
            moves = record.get("best_moves", "暂无")
            pushes = record.get("best_pushes", "暂无")
            line = f"{index:02d} {LEVELS[index - 1].name}      {moves}      {pushes}"
            text = self.font_small.render(line, True, TEXT)
            self.screen.blit(text, text.get_rect(center=(self.window_size[0] // 2, y)))
            y += s(26)
        self._add_button("menu", "返回菜单", pygame.Rect((self.window_size[0] - s(200)) // 2, s(720), s(200), s(46)))

    def _draw_header(self) -> None:
        title = self.font_large.render(f"第 {self.session.level_index} 关  {self.session.level.name}", True, TEXT)
        self.screen.blit(title, (s(28), s(20)))
        info = f"步数 {self.session.moves}    推动 {self.session.pushes}"
        record = self.session.current_record()
        if "best_moves" in record:
            info += f"    最佳 {record['best_moves']} 步 / {record['best_pushes']} 推"
        text = self.font_small.render(info, True, TEXT)
        self.screen.blit(text, (s(28), s(64)))

    def _draw_board(self) -> None:
        level = self.session.level
        for row in range(level.rows):
            for col in range(level.cols):
                x = self.origin_x + col * self.cell
                y = self.origin_y + row * self.cell
                rect = pygame.Rect(x, y, self.cell - s(2), self.cell - s(2))
                if (row, col) in level.walls:
                    pygame.draw.rect(self.screen, WALL, rect, border_radius=s(4))
                    continue
                pygame.draw.rect(self.screen, FLOOR, rect, border_radius=s(4))
                if (row, col) in level.targets:
                    pygame.draw.circle(self.screen, TARGET, rect.center, max(s(6), self.cell // 6))
                if (row, col) in self.session.boxes:
                    color = BOX_DONE if (row, col) in level.targets else BOX
                    inset = self.cell // 6
                    box = rect.inflate(-inset, -inset)
                    pygame.draw.rect(self.screen, color, box, border_radius=s(6))
                if (row, col) == self.session.player:
                    pygame.draw.circle(self.screen, PLAYER, rect.center, max(s(8), self.cell // 4))

    def _draw_footer(self) -> None:
        y = self.window_size[1] - s(78)
        labels = [("pause", "暂停"), ("undo", "悔棋"), ("restart", "重开"), ("hint", "提示"), ("menu", "菜单")]
        if self.auto_demo:
            labels[1] = ("restart", "重开")
            labels = [("pause", "暂停"), ("restart", "重开"), ("menu", "菜单"), ("quit", "退出")]
        width = s(90)
        gap = s(12)
        total = len(labels) * width + (len(labels) - 1) * gap
        x = (self.window_size[0] - total) // 2
        for name, label in labels:
            self._add_button(name, label, pygame.Rect(x, y, width, s(38)))
            x += width + gap
        hint = "自动演示中，P暂停   R重开" if self.auto_demo else "方向键移动   P暂停   U悔棋   R重开   H提示"
        text = self.font_small.render(hint, True, TEXT)
        self.screen.blit(text, text.get_rect(center=(self.window_size[0] // 2, self.window_size[1] - s(24))))

    def _draw_overlay(self, title: str, actions: list[tuple[str, str]], extra: str = "") -> None:
        veil = pygame.Surface(self.window_size, pygame.SRCALPHA)
        veil.fill((46, 52, 64, 190))
        self.screen.blit(veil, (0, 0))
        panel_height = s(110) + len(actions) * s(52) + (s(28) if extra else 0)
        panel_width = min(s(420), self.window_size[0] - s(40))
        panel = pygame.Rect((self.window_size[0] - panel_width) // 2, s(150), panel_width, panel_height)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=s(10))
        self._blit_center(title, self.font_large, TEXT, s(190))
        if extra:
            self._blit_center(extra, self.font_small, TEXT, s(228))
        top = s(260) if extra else s(240)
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

    def _resize_for_board(self) -> None:
        level = self.session.level
        base_cell = 44 if max(level.rows, level.cols) <= 8 else 38
        self.cell = s(base_cell)
        board_w = level.cols * self.cell
        board_h = level.rows * self.cell
        width = max(MENU_SIZE[0], board_w + s(80))
        height = max(s(520), s(140) + board_h + s(110))
        self.origin_x = (width - board_w) // 2
        self.origin_y = s(140)
        self._set_window((width, height))

    def _set_window(self, size: tuple[int, int]) -> None:
        self.window_size = size
        self.screen = pygame.display.set_mode(size)
