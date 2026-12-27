"""pygame-ce 界面：状态机、事件处理和中文菜单。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from minesweeper.board import (
    DIFFICULTY_LABELS,
    SIZE_LABELS,
    cell_from_pixel,
    mine_count_for,
)
from minesweeper.fonts import find_chinese_font
from minesweeper.session import GameSession
from minesweeper.solver import choose_action
from minesweeper.storage import record_key

FPS = 60
MENU_SIZE = (760, 680)
AUTO_STEP_MS = 450

MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
WON = "WON"
OVER = "OVER"
RECORDS = "RECORDS"

BG = (192, 192, 192)
HEADER_BG = (160, 160, 160)
CELL_HIDDEN = (189, 189, 189)
CELL_OPEN = (220, 220, 220)
CELL_BORDER_LIGHT = (255, 255, 255)
CELL_BORDER_DARK = (128, 128, 128)
TEXT_DARK = (20, 20, 20)
TEXT_LIGHT = (250, 250, 250)
BUTTON = (70, 90, 130)
BUTTON_ACTIVE = (40, 120, 70)
BUTTON_TEXT = (250, 250, 250)
PANEL = (230, 230, 230)
MINE_RED = (180, 30, 30)
FLAG_RED = (200, 40, 40)
HINT = (30, 90, 180)
NUMBER_COLORS = {
    1: (0, 0, 255),
    2: (0, 128, 0),
    3: (255, 0, 0),
    4: (0, 0, 128),
    5: (128, 0, 0),
    6: (0, 128, 128),
    7: (0, 0, 0),
    8: (128, 128, 128),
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
        pygame.display.set_caption("扫雷")
        self.screen = pygame.display.set_mode(MENU_SIZE)
        self.clock = pygame.time.Clock()
        font_path = str(find_chinese_font())
        self.font_title = pygame.font.Font(font_path, 48)
        self.font_large = pygame.font.Font(font_path, 28)
        self.font_mid = pygame.font.Font(font_path, 22)
        self.font_small = pygame.font.Font(font_path, 16)
        self.font_cell = pygame.font.Font(font_path, 18)
        self.session = session or GameSession(record_path=record_path)
        self.state = MENU
        self.running = True
        self.headless = headless
        self.message = ""
        self.buttons: list[Button] = []
        self.size = "small"
        self.difficulty = "low"
        self.auto_demo = False
        self.ai_status = ""
        self.last_ai_tick = 0
        self.hint_enabled = True
        self.hint_action = None
        self.origin_x = 24
        self.origin_y = 120
        self.cell = 32
        self.window_size = MENU_SIZE

    def start_game(self, auto_demo: bool = False) -> None:
        self.session.start(self.size, self.difficulty)
        self.state = PLAYING
        self.message = ""
        self.auto_demo = auto_demo
        self.ai_status = "AI 正在根据可见数字思考下一步…" if auto_demo else ""
        self.last_ai_tick = pygame.time.get_ticks()
        self._resize_for_board()
        self._refresh_hint()

    def pause(self) -> None:
        if self.state == PLAYING:
            self.state = PAUSED
            self.session.pause_clock()

    def resume(self) -> None:
        if self.state == PAUSED:
            self.state = PLAYING
            self.session.resume_clock()
            self._refresh_hint()

    def end_game(self, message: str = "本局结束") -> None:
        self.session.pause_clock()
        self.state = OVER
        self.message = message

    def quit(self) -> None:
        self.running = False

    def handle_command(self, command: str) -> None:
        if command.startswith("size-"):
            self.size = command.split("-", 1)[1]
            return
        if command.startswith("diff-"):
            self.difficulty = command.split("-", 1)[1]
            return
        if command == "start":
            self.start_game(auto_demo=False)
        elif command == "auto":
            self.start_game(auto_demo=True)
        elif command == "records":
            self.state = RECORDS
            self._set_window(MENU_SIZE)
        elif command == "pause":
            self.pause()
        elif command == "resume":
            self.resume()
        elif command == "end":
            if self.state in (PLAYING, PAUSED):
                self.end_game("本局已结束")
        elif command == "quit":
            self.quit()
        elif command == "restart":
            if self.state != MENU:
                self.start_game(auto_demo=self.auto_demo)
        elif command == "menu":
            self.state = MENU
            self.message = ""
            self.auto_demo = False
            self.ai_status = ""
            self.hint_action = None
            self._set_window(MENU_SIZE)
        elif command == "hint":
            if not self.auto_demo and self.state == PLAYING:
                self.hint_enabled = not self.hint_enabled
                self._refresh_hint()

    def handle_reveal(self, row: int, col: int) -> None:
        if self.state != PLAYING or self.auto_demo:
            return
        board = self.session.board
        if board.revealed[row][col]:
            self.session.chord(row, col)
        else:
            self.session.reveal(row, col)
        self._after_board_change()

    def handle_flag(self, row: int, col: int) -> None:
        if self.state != PLAYING or self.auto_demo:
            return
        self.session.toggle_flag(row, col)
        self._refresh_hint()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.quit()
            return
        if event.type == pygame.KEYDOWN:
            self._handle_key(event.key)
            return
        if event.type == pygame.MOUSEBUTTONDOWN:
            self._handle_click(event.pos, event.button)

    def _handle_key(self, key: int) -> None:
        if key == pygame.K_p:
            if self.state == PLAYING:
                self.pause()
            elif self.state == PAUSED:
                self.resume()
            return
        if key == pygame.K_r:
            self.handle_command("restart")
            return
        if key == pygame.K_h:
            self.handle_command("hint")
            return
        if key == pygame.K_ESCAPE:
            if self.state == PLAYING:
                self.pause()
            elif self.state == PAUSED:
                self.resume()
            elif self.state == MENU:
                self.quit()
            elif self.state in (WON, OVER, RECORDS):
                self.handle_command("menu")

    def _handle_click(self, pos: tuple[int, int], button: int) -> None:
        for item in self.buttons:
            if item.rect.collidepoint(pos):
                self.handle_command(item.name)
                return
        if self.state != PLAYING:
            return
        cell = cell_from_pixel(
            pos[0],
            pos[1],
            self.origin_x,
            self.origin_y,
            self.cell,
            self.session.board.rows,
            self.session.board.cols,
        )
        if cell is None:
            return
        row, col = cell
        if button == 1:
            self.handle_reveal(row, col)
        elif button == 3:
            self.handle_flag(row, col)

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
        self.ai_status = "AI 正在根据可见数字思考下一步…"
        action = choose_action(self.session.visible_view())
        if action is None:
            if self.session.board.won:
                self.state = WON
                self.message = "自动演示完成：扫雷成功"
            elif not self.session.board.lost:
                self.end_game("自动演示结束：没有可执行步骤")
            return
        self.ai_status = f"AI 决定{action.label().replace('下一步：', '')}"
        if action.kind == "flag":
            self.session.toggle_flag(action.row, action.col)
            self._after_board_change()
        else:
            self.session.reveal(action.row, action.col)
            self._after_board_change()

    def _after_board_change(self) -> None:
        if self.session.board.lost:
            self.session.pause_clock()
            self.state = OVER
            self.message = "踩到地雷，本局失败"
            return
        if self.session.board.won:
            self.session.pause_clock()
            self.state = WON
            self.message = "自动演示完成：扫雷成功" if self.auto_demo else "扫雷成功"
            return
        if self.state == PLAYING:
            self._refresh_hint()

    def _refresh_hint(self) -> None:
        if self.auto_demo or not self.hint_enabled or self.state not in (PLAYING, PAUSED):
            self.hint_action = None
            return
        self.hint_action = choose_action(self.session.visible_view())

    def hint_text(self) -> str:
        if self.auto_demo or not self.hint_enabled or self.state != PLAYING:
            return ""
        if self.hint_action is None:
            return "下一步：暂无建议"
        return self.hint_action.label()

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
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
                    self.screen.blit(hint, hint.get_rect(center=(self.window_size[0] // 2, 96)))
            if self.state == PAUSED:
                self._draw_overlay(
                    "已暂停",
                    [("resume", "继续游戏"), ("restart", "重新开始"), ("end", "结束本局"), ("quit", "退出")],
                )
            elif self.state == WON:
                extra = f"用时 {self._format_time(self.session.elapsed())}    得分 {self.session.score}"
                self._draw_overlay(
                    self.message or "扫雷成功",
                    [("restart", "重新开始"), ("menu", "返回菜单"), ("quit", "退出")],
                    extra=extra,
                )
            elif self.state == OVER:
                extra = f"用时 {self._format_time(self.session.elapsed())}    得分 {self.session.score}"
                self._draw_overlay(
                    self.message or "本局结束",
                    [("restart", "重新开始"), ("menu", "返回菜单"), ("quit", "退出")],
                    extra=extra,
                )
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _draw_menu(self) -> None:
        self._blit_center("扫雷", self.font_title, TEXT_DARK, 70)
        self._blit_center("翻开安全格，标出地雷", self.font_mid, TEXT_DARK, 120)
        self._blit_center("选择棋盘", self.font_mid, TEXT_DARK, 170)
        self._draw_choice_row(
            200,
            [("size-small", "小 9×9"), ("size-medium", "中 16×16"), ("size-large", "大 16×30")],
            current=f"size-{self.size}",
        )
        self._blit_center("选择难度", self.font_mid, TEXT_DARK, 270)
        mines = mine_count_for(self.size, self.difficulty)
        self._draw_choice_row(
            300,
            [("diff-low", "低"), ("diff-medium", "中"), ("diff-high", "高")],
            current=f"diff-{self.difficulty}",
        )
        self._blit_center(
            f"当前：{SIZE_LABELS[self.size]}棋盘 / {DIFFICULTY_LABELS[self.difficulty]}难度 / {mines} 雷",
            self.font_small,
            TEXT_DARK,
            360,
        )
        record = self.session.records.get(record_key(self.size, self.difficulty), {})
        best_score = record.get("best_score", "暂无")
        best_time = self._format_time(record["best_time"]) if "best_time" in record else "暂无"
        self._blit_center(f"最佳分数 {best_score}    最佳时间 {best_time}", self.font_small, TEXT_DARK, 388)
        self._add_button("start", "开始游戏", pygame.Rect(280, 430, 200, 46))
        self._add_button("auto", "自动演示", pygame.Rect(280, 488, 200, 46))
        self._add_button("records", "查看记录", pygame.Rect(280, 546, 200, 46))
        self._add_button("quit", "退出", pygame.Rect(280, 604, 200, 46))

    def _draw_choice_row(self, y: int, items: list[tuple[str, str]], current: str) -> None:
        width = 140
        gap = 16
        total = len(items) * width + (len(items) - 1) * gap
        x = (self.window_size[0] - total) // 2
        for name, label in items:
            rect = pygame.Rect(x, y, width, 42)
            color = BUTTON_ACTIVE if name == current else BUTTON
            pygame.draw.rect(self.screen, color, rect, border_radius=6)
            text = self.font_mid.render(label, True, BUTTON_TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))
            self.buttons.append(Button(name, label, rect))
            x += width + gap

    def _draw_records(self) -> None:
        self._blit_center("最佳记录", self.font_title, TEXT_DARK, 60)
        y = 120
        header = self.font_small.render("组合                  最佳分数        最佳时间", True, TEXT_DARK)
        self.screen.blit(header, header.get_rect(center=(self.window_size[0] // 2, y)))
        y += 36
        for size in ("small", "medium", "large"):
            for difficulty in ("low", "medium", "high"):
                record = self.session.records.get(record_key(size, difficulty), {})
                score = record.get("best_score", "暂无")
                elapsed = self._format_time(record["best_time"]) if "best_time" in record else "暂无"
                line = (
                    f"{SIZE_LABELS[size]}棋盘 / {DIFFICULTY_LABELS[difficulty]}难度"
                    f"      {score}      {elapsed}"
                )
                text = self.font_mid.render(line, True, TEXT_DARK)
                self.screen.blit(text, text.get_rect(center=(self.window_size[0] // 2, y)))
                y += 40
        self._add_button("menu", "返回菜单", pygame.Rect(280, 600, 200, 46))

    def _draw_header(self) -> None:
        title = self.font_large.render("扫雷", True, TEXT_DARK)
        self.screen.blit(title, (24, 20))
        info = (
            f"{SIZE_LABELS[self.session.size]}棋盘  "
            f"{DIFFICULTY_LABELS[self.session.difficulty]}难度  "
            f"剩余雷 {self.session.board.remaining_flags()}  "
            f"时间 {self._format_time(self.session.elapsed())}  "
            f"分数 {self.session.score}"
        )
        text = self.font_small.render(info, True, TEXT_DARK)
        self.screen.blit(text, (24, 60))

    def _draw_board(self) -> None:
        board = self.session.board
        for row in range(board.rows):
            for col in range(board.cols):
                x = self.origin_x + col * self.cell
                y = self.origin_y + row * self.cell
                rect = pygame.Rect(x, y, self.cell - 1, self.cell - 1)
                opened = board.revealed[row][col]
                pygame.draw.rect(self.screen, CELL_OPEN if opened else CELL_HIDDEN, rect)
                pygame.draw.line(self.screen, CELL_BORDER_LIGHT, rect.topleft, rect.topright)
                pygame.draw.line(self.screen, CELL_BORDER_LIGHT, rect.topleft, rect.bottomleft)
                pygame.draw.line(self.screen, CELL_BORDER_DARK, rect.bottomleft, rect.bottomright)
                pygame.draw.line(self.screen, CELL_BORDER_DARK, rect.topright, rect.bottomright)
                if opened:
                    if board.mines[row][col]:
                        pygame.draw.circle(self.screen, MINE_RED, rect.center, max(4, self.cell // 5))
                    elif board.counts[row][col] > 0:
                        color = NUMBER_COLORS.get(board.counts[row][col], TEXT_DARK)
                        text = self.font_cell.render(str(board.counts[row][col]), True, color)
                        self.screen.blit(text, text.get_rect(center=rect.center))
                elif board.flagged[row][col]:
                    pygame.draw.polygon(
                        self.screen,
                        FLAG_RED,
                        [
                            (rect.centerx - 2, rect.top + 6),
                            (rect.centerx - 2, rect.centery + 2),
                            (rect.right - 6, rect.top + 12),
                        ],
                    )
                    pygame.draw.line(
                        self.screen,
                        TEXT_DARK,
                        (rect.centerx - 2, rect.top + 6),
                        (rect.centerx - 2, rect.bottom - 6),
                        2,
                    )
                if (
                    self.hint_action
                    and self.state == PLAYING
                    and not self.auto_demo
                    and self.hint_action.row == row
                    and self.hint_action.col == col
                ):
                    pygame.draw.rect(self.screen, HINT, rect, 2)

    def _draw_footer(self) -> None:
        y = self.window_size[1] - 78
        labels = [("pause", "暂停"), ("restart", "重开"), ("hint", "提示"), ("end", "结束"), ("quit", "退出")]
        width = 84
        gap = 10
        total = len(labels) * width + (len(labels) - 1) * gap
        x = (self.window_size[0] - total) // 2
        for name, label in labels:
            self._add_button(name, label, pygame.Rect(x, y, width, 36))
            x += width + gap
        hint = "自动演示中，P暂停   R重开" if self.auto_demo else "左键翻开  右键标旗  P暂停  R重开  H提示"
        text = self.font_small.render(hint, True, TEXT_DARK)
        self.screen.blit(text, text.get_rect(center=(self.window_size[0] // 2, self.window_size[1] - 24)))

    def _draw_overlay(self, title: str, actions: list[tuple[str, str]], extra: str = "") -> None:
        veil = pygame.Surface(self.window_size, pygame.SRCALPHA)
        veil.fill((220, 220, 220, 180))
        self.screen.blit(veil, (0, 0))
        panel_height = 120 + len(actions) * 50 + (30 if extra else 0)
        panel_width = min(420, self.window_size[0] - 40)
        panel = pygame.Rect((self.window_size[0] - panel_width) // 2, 160, panel_width, panel_height)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=10)
        self._blit_center(title, self.font_large, TEXT_DARK, 200)
        if extra:
            self._blit_center(extra, self.font_small, TEXT_DARK, 238)
        top = 270 if extra else 250
        for index, (name, label) in enumerate(actions):
            self._add_button(
                name,
                label,
                pygame.Rect(self.window_size[0] // 2 - 100, top + index * 50, 200, 42),
            )

    def _add_button(self, name: str, label: str, rect: pygame.Rect) -> None:
        pygame.draw.rect(self.screen, BUTTON, rect, border_radius=6)
        text = self.font_mid.render(label, True, BUTTON_TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))
        self.buttons.append(Button(name, label, rect))

    def _blit_center(self, text: str, font: pygame.font.Font, color: tuple[int, int, int], y: int) -> None:
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(self.window_size[0] // 2, y)))

    def _resize_for_board(self) -> None:
        rows = self.session.board.rows
        cols = self.session.board.cols
        self.cell = 36 if cols <= 9 else 30 if cols <= 16 else 24
        self.origin_x = 24
        self.origin_y = 120
        width = max(MENU_SIZE[0], self.origin_x * 2 + cols * self.cell)
        height = self.origin_y + rows * self.cell + 110
        self._set_window((width, height))
        cell_font = 20 if self.cell >= 30 else 16
        self.font_cell = pygame.font.Font(str(find_chinese_font()), cell_font)

    def _set_window(self, size: tuple[int, int]) -> None:
        self.window_size = size
        self.screen = pygame.display.set_mode(size)

    def _format_time(self, elapsed: float) -> str:
        total = max(0, int(elapsed))
        minutes, seconds = divmod(total, 60)
        return f"{minutes:02d}:{seconds:02d}"
