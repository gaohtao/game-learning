"""pygame-ce 界面：状态机、事件处理和中文菜单。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from klotski.board import (
    COLS,
    DIRECTION_LABELS,
    PIECE_NAMES,
    ROWS,
    can_move,
    cell_from_pixel,
    piece_at,
    pieces_from_state,
)
from klotski.fonts import find_chinese_font
from klotski.layouts import LAYOUT_COUNT, LAYOUTS
from klotski.session import GameSession
from klotski.solver import ALGORITHM_LABELS, ALGORITHMS, choose_move, solve

FPS = 60
SCALE = 2
AUTO_STEP_MS = 220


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
BOARD = (76, 86, 106)
EMPTY = (67, 76, 94)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
HINT = (235, 203, 139)
SELECT_EDGE = (235, 203, 139)
EXIT_COLOR = (191, 97, 106)

PIECE_COLORS = {
    1: (191, 97, 106),
    2: (208, 135, 72),
    3: (94, 129, 172),
    4: (129, 161, 193),
    5: (163, 190, 140),
    6: (180, 142, 173),
    7: (216, 222, 233),
    8: (216, 222, 233),
    9: (216, 222, 233),
    10: (216, 222, 233),
}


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
        pygame.display.set_caption("华容道")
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
        self.layout_index = 1
        self.algorithm = "astar"
        self.auto_demo = False
        self.ai_status = ""
        self.ai_path: list[tuple[int, str]] = []
        self.last_ai_tick = 0
        self.hint_enabled = True
        self.hint_move: tuple[int, str] | None = None
        self.cached_path: list[tuple[int, str]] = []
        self.selected_pid: int | None = None
        self.origin_x = s(40)
        self.origin_y = s(140)
        self.cell = s(80)
        self.window_size = MENU_SIZE

    def start_game(self, auto_demo: bool = False) -> None:
        self.session.start(self.layout_index)
        self.state = PLAYING
        self.message = ""
        self.auto_demo = auto_demo
        self.selected_pid = None
        self.ai_path = []
        self.cached_path = []
        self.ai_status = ""
        if auto_demo:
            path = self._solve_current()
            self.ai_path = path or []
            label = ALGORITHM_LABELS[self.algorithm]
            self.ai_status = f"AI 正在用{label}演示…" if path else "自动演示结束：当前开局没有找到通路"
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
        if command.startswith("layout-"):
            self.layout_index = int(command.split("-", 1)[1])
            self.start_game(auto_demo=False)
            return
        if command.startswith("algo-"):
            algorithm = command.split("-", 1)[1]
            if algorithm in ALGORITHMS:
                self.algorithm = algorithm
                self.cached_path = []
                if self.state == PLAYING:
                    self._refresh_hint()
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
                self.selected_pid = None
                self.cached_path = []
                self._refresh_hint()
        elif command == "next":
            if self.session.has_next_layout():
                self.layout_index = self.session.layout_index + 1
                self.start_game(auto_demo=self.auto_demo)
        elif command == "menu":
            self.state = MENU
            self.message = ""
            self.auto_demo = False
            self.ai_status = ""
            self.ai_path = []
            self.hint_move = None
            self.cached_path = []
            self.selected_pid = None
            self._set_window(MENU_SIZE)
        elif command == "hint":
            if not self.auto_demo and self.state == PLAYING:
                self.hint_enabled = not self.hint_enabled
                self._refresh_hint()

    def handle_piece_move(self, direction: str) -> None:
        if self.state != PLAYING or self.auto_demo or self.selected_pid is None:
            return
        pid = self.selected_pid
        if self.session.move(pid, direction):
            if self.cached_path and self.cached_path[0] == (pid, direction):
                self.cached_path.pop(0)
            else:
                self.cached_path = []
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

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        self._update_auto_demo()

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
                if self.session.has_next_layout():
                    actions.insert(0, ("next", "下一局"))
                extra = f"步数 {self.session.moves}"
                self._draw_overlay(self.message or "曹操已突出重围", actions, extra=extra)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def hint_text(self) -> str:
        if self.auto_demo or not self.hint_enabled or self.state != PLAYING:
            return ""
        if not self.hint_move:
            return "下一步：暂无建议"
        pid, direction = self.hint_move
        return f"下一步：{PIECE_NAMES[pid]}向{DIRECTION_LABELS[direction]}"

    def _solve_current(self) -> list[tuple[int, str]] | None:
        path = solve(self.session.state, algorithm=self.algorithm)
        if path is None and self.algorithm != "astar":
            path = solve(self.session.state, algorithm="astar")
        return path

    def _handle_key(self, key: int) -> None:
        mapping = {
            pygame.K_UP: "up",
            pygame.K_DOWN: "down",
            pygame.K_LEFT: "left",
            pygame.K_RIGHT: "right",
        }
        if key in mapping:
            self.handle_piece_move(mapping[key])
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
        if self.state != PLAYING or self.auto_demo:
            return
        cell = cell_from_pixel(pos[0], pos[1], self.origin_x, self.origin_y, self.cell)
        if cell is None:
            return
        pid = piece_at(self.session.state, cell[0], cell[1])
        self.selected_pid = pid or None

    def _update_auto_demo(self) -> None:
        if not self.auto_demo or self.state != PLAYING:
            return
        now = pygame.time.get_ticks()
        if now - self.last_ai_tick < AUTO_STEP_MS:
            return
        self.last_ai_tick = now
        if not self.ai_path:
            move = choose_move(self.session.state, algorithm=self.algorithm)
            if move is None:
                self.ai_status = "自动演示结束：当前局面没有找到通路"
                return
        else:
            move = self.ai_path.pop(0)
        pid, direction = move
        self.selected_pid = pid
        self.ai_status = f"AI 决定让{PIECE_NAMES[pid]}向{DIRECTION_LABELS[direction]}"
        self.session.move(pid, direction)
        self._after_move()

    def _after_move(self) -> None:
        if self.session.won:
            self.state = WON
            self.message = "自动演示完成：曹操已突出重围" if self.auto_demo else "曹操已突出重围"
            return
        if self.state == PLAYING:
            self._refresh_hint()

    def _refresh_hint(self) -> None:
        if self.auto_demo or not self.hint_enabled or self.state not in (PLAYING, PAUSED):
            self.hint_move = None
            return
        if self.cached_path:
            pid, direction = self.cached_path[0]
            if not can_move(self.session.state, pid, direction):
                self.cached_path = []
        if not self.cached_path:
            self.cached_path = self._solve_current() or []
        self.hint_move = self.cached_path[0] if self.cached_path else None

    def _draw_menu(self) -> None:
        self._blit_center("华容道", self.font_title, TEXT, s(56))
        self._blit_center("移动棋子，让曹操从下方出口离开", self.font_mid, TEXT, s(104))
        self._blit_center(
            f"当前开局 {self.layout_index}  {LAYOUTS[self.layout_index - 1][0]}    已通关 {self.session.cleared_count()}/{LAYOUT_COUNT}",
            self.font_small,
            TEXT,
            s(148),
        )
        button_x = (self.window_size[0] - s(220)) // 2
        self._add_button("start", "开始游戏", pygame.Rect(button_x, s(188), s(220), s(46)))
        self._add_button("select", "选择开局", pygame.Rect(button_x, s(246), s(220), s(46)))
        self._add_button("auto", "自动演示", pygame.Rect(button_x, s(304), s(220), s(46)))
        self._add_button("records", "查看记录", pygame.Rect(button_x, s(362), s(220), s(46)))
        self._add_button("quit", "退出", pygame.Rect(button_x, s(420), s(220), s(46)))
        self._blit_center("搜索算法", self.font_small, TEXT, s(492))
        algo_w, algo_h, gap = s(140), s(42), s(16)
        total = len(ALGORITHMS) * algo_w + (len(ALGORITHMS) - 1) * gap
        left = (self.window_size[0] - total) // 2
        for index, algorithm in enumerate(ALGORITHMS):
            rect = pygame.Rect(left + index * (algo_w + gap), s(516), algo_w, algo_h)
            color = BUTTON_ACTIVE if algorithm == self.algorithm else BUTTON
            pygame.draw.rect(self.screen, color, rect, border_radius=s(6))
            text = self.font_mid.render(ALGORITHM_LABELS[algorithm], True, TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))
            self.buttons.append(Button(f"algo-{algorithm}", ALGORITHM_LABELS[algorithm], rect))
        self._blit_center("先点选棋子，再用方向键移动    U悔棋    R重开    H提示", self.font_small, TEXT, s(590))
        self._blit_center("界面按 2 倍分辨率绘制", self.font_small, TEXT, s(626))

    def _draw_select(self) -> None:
        self._blit_center("选择开局", self.font_title, TEXT, s(56))
        cols = 5
        width, height, gap = s(140), s(70), s(16)
        total = cols * width + (cols - 1) * gap
        left = (self.window_size[0] - total) // 2
        top = s(120)
        for index in range(1, LAYOUT_COUNT + 1):
            row, col = divmod(index - 1, cols)
            rect = pygame.Rect(left + col * (width + gap), top + row * (height + gap), width, height)
            cleared = self.session.records.get(str(index), {}).get("cleared")
            color = BUTTON_ACTIVE if cleared else BUTTON
            pygame.draw.rect(self.screen, color, rect, border_radius=s(6))
            label = self.font_mid.render(f"{index}", True, TEXT)
            name = self.font_small.render(LAYOUTS[index - 1][0], True, TEXT)
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.centery - s(12))))
            self.screen.blit(name, name.get_rect(center=(rect.centerx, rect.centery + s(14))))
            self.buttons.append(Button(f"layout-{index}", str(index), rect))
        self._add_button("menu", "返回菜单", pygame.Rect((self.window_size[0] - s(200)) // 2, s(640), s(200), s(46)))

    def _draw_records(self) -> None:
        self._blit_center("通关记录", self.font_title, TEXT, s(50))
        y = s(110)
        header = self.font_small.render("开局                  最少步数", True, TEXT)
        self.screen.blit(header, header.get_rect(center=(self.window_size[0] // 2, y)))
        y += s(32)
        for index in range(1, LAYOUT_COUNT + 1):
            record = self.session.records.get(str(index), {})
            moves = record.get("best_moves", "暂无")
            line = f"{index:02d} {LAYOUTS[index - 1][0]}      {moves}"
            text = self.font_small.render(line, True, TEXT)
            self.screen.blit(text, text.get_rect(center=(self.window_size[0] // 2, y)))
            y += s(26)
        self._add_button("menu", "返回菜单", pygame.Rect((self.window_size[0] - s(200)) // 2, s(720), s(200), s(46)))

    def _draw_header(self) -> None:
        title = self.font_large.render(
            f"第 {self.session.layout_index} 局  {self.session.layout_name}",
            True,
            TEXT,
        )
        self.screen.blit(title, (s(28), s(20)))
        info = f"步数 {self.session.moves}    算法 {ALGORITHM_LABELS[self.algorithm]}"
        record = self.session.current_record()
        if "best_moves" in record:
            info += f"    最佳 {record['best_moves']} 步"
        if self.selected_pid:
            info += f"    已选 {PIECE_NAMES[self.selected_pid]}"
        text = self.font_small.render(info, True, TEXT)
        self.screen.blit(text, (s(28), s(64)))

    def _draw_board(self) -> None:
        board_rect = pygame.Rect(
            self.origin_x - s(8),
            self.origin_y - s(8),
            COLS * self.cell + s(16),
            ROWS * self.cell + s(16),
        )
        pygame.draw.rect(self.screen, BOARD, board_rect, border_radius=s(8))
        for row in range(ROWS):
            for col in range(COLS):
                x = self.origin_x + col * self.cell
                y = self.origin_y + row * self.cell
                rect = pygame.Rect(x + s(3), y + s(3), self.cell - s(6), self.cell - s(6))
                pygame.draw.rect(self.screen, EMPTY, rect, border_radius=s(4))
        exit_rect = pygame.Rect(
            self.origin_x + self.cell,
            self.origin_y + ROWS * self.cell - s(6),
            self.cell * 2,
            s(10),
        )
        pygame.draw.rect(self.screen, EXIT_COLOR, exit_rect, border_radius=s(3))
        hint_pid = self.hint_move[0] if self.hint_move and self.hint_enabled and not self.auto_demo else None
        for piece in pieces_from_state(self.session.state):
            x = self.origin_x + piece.col * self.cell
            y = self.origin_y + piece.row * self.cell
            rect = pygame.Rect(
                x + s(4),
                y + s(4),
                piece.width * self.cell - s(8),
                piece.height * self.cell - s(8),
            )
            color = PIECE_COLORS[piece.pid]
            pygame.draw.rect(self.screen, color, rect, border_radius=s(8))
            if piece.pid == self.selected_pid or piece.pid == hint_pid:
                pygame.draw.rect(self.screen, SELECT_EDGE, rect, width=s(3), border_radius=s(8))
            text_color = (46, 52, 64) if piece.pid >= 7 else TEXT
            label = self.font_mid.render(piece.name, True, text_color)
            self.screen.blit(label, label.get_rect(center=rect.center))

    def _draw_footer(self) -> None:
        y = self.window_size[1] - s(78)
        labels = [("pause", "暂停"), ("undo", "悔棋"), ("restart", "重开"), ("hint", "提示"), ("menu", "菜单")]
        if self.auto_demo:
            labels = [("pause", "暂停"), ("restart", "重开"), ("menu", "菜单"), ("quit", "退出")]
        width = s(90)
        gap = s(12)
        total = len(labels) * width + (len(labels) - 1) * gap
        x = (self.window_size[0] - total) // 2
        for name, label in labels:
            self._add_button(name, label, pygame.Rect(x, y, width, s(38)))
            x += width + gap
        hint = "自动演示中，P暂停   R重开" if self.auto_demo else "点选棋子后用方向键移动   P暂停   U悔棋   R重开   H提示"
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
        self.cell = s(80)
        board_w = COLS * self.cell
        board_h = ROWS * self.cell
        width = max(MENU_SIZE[0], board_w + s(80))
        height = max(MENU_SIZE[1], s(140) + board_h + s(120))
        self.origin_x = (width - board_w) // 2
        self.origin_y = s(140)
        self._set_window((width, height))

    def _set_window(self, size: tuple[int, int]) -> None:
        self.window_size = size
        self.screen = pygame.display.set_mode(size)
