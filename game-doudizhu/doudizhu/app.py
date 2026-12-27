"""pygame-ce 界面：叫分、选牌和自动出牌。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from doudizhu.cards import Card
from doudizhu.fonts import find_chinese_font
from doudizhu.session import BIDDING, OVER, PLAYING, GameSession

FPS = 60
SCALE = 2


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))
PLAY_SIZE = (s(960), s(720))

MENU = "MENU"
TABLE = "TABLE"

BG = (28, 32, 42)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
CARD_BG = (244, 241, 232)
CARD_SEL = (255, 230, 150)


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
        pygame.display.set_caption("斗地主")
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
        self.selected: set[int] = set()
        self.card_rects: list[tuple[int, pygame.Rect]] = []
        self.ai_timer = 0

    def start_game(self) -> None:
        self.session.start(self.mode)
        self.selected = set()
        self.state = TABLE
        self.ai_timer = 20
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
        elif command.startswith("bid-"):
            if self.session.phase == BIDDING and self.session.current == 0 and self.session.mode == "1.0":
                self.session.bid(int(command.split("-", 1)[1]))
                self.ai_timer = 20
        elif command == "play":
            self._play_selected()
        elif command == "pass":
            if self.session.phase == PLAYING and self.session.current == 0 and self.session.mode == "1.0":
                self.session.pass_turn()
                self.selected = set()
                self.ai_timer = 20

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
            if self.state == TABLE and self.session.phase == PLAYING and self.session.current == 0 and self.session.mode == "1.0":
                for index, rect in self.card_rects:
                    if rect.collidepoint(event.pos):
                        if index in self.selected:
                            self.selected.remove(index)
                        else:
                            self.selected.add(index)
                        return

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        if self.state != TABLE or self.session.phase == OVER:
            return
        need_ai = self.session.mode == "2.0" or self.session.current != 0
        if need_ai:
            self.ai_timer -= 1
            if self.ai_timer <= 0:
                self.session.tick_ai()
                self.ai_timer = 24

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        else:
            self._draw_table()
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _play_selected(self) -> None:
        if self.session.phase != PLAYING or self.session.current != 0 or self.session.mode != "1.0":
            return
        hand = self.session.hands[0]
        cards = [hand[index] for index in sorted(self.selected) if index < len(hand)]
        if self.session.play(cards):
            self.selected = set()
            self.ai_timer = 20

    def _draw_menu(self) -> None:
        self._center("斗地主", self.font_title, s(56))
        self._center("叫分、出牌、跟牌，规则仿照欢乐斗地主", self.font_mid, s(108))
        self._choice_row(
            [("mode-1.0", "1.0 手动", self.mode == "1.0"), ("mode-2.0", "2.0 自动", self.mode == "2.0")],
            s(170),
        )
        x = (self.window_size[0] - s(220)) // 2
        self._button("start", "开始游戏", pygame.Rect(x, s(250), s(220), s(46)))
        self._button("quit", "退出", pygame.Rect(x, s(308), s(220), s(46)))
        self._center(f"胜场 {self.session.wins}", self.font_small, s(400))
        self._center("点击选牌，再按出牌。界面按 2 倍分辨率绘制", self.font_small, s(470))

    def _draw_table(self) -> None:
        session = self.session
        title = f"{session.mode}    {session.message}    胜场 {session.wins}"
        self.screen.blit(self.font_small.render(title, True, TEXT), (s(16), s(12)))
        self._draw_hand(session.hands[1], s(16), s(48), face_up=session.mode == "2.0" or session.phase == OVER, label="玩家2")
        self._draw_hand(session.hands[2], s(500), s(48), face_up=session.mode == "2.0" or session.phase == OVER, label="玩家3")
        if session.landlord is not None:
            role = ["", "", ""]
            for i in range(3):
                role[i] = "地主" if i == session.landlord else "农民"
            info = f"地主是玩家{session.landlord + 1}    当前玩家{session.current + 1}    底牌 {' '.join(card.label() for card in session.bottom)}"
            self.screen.blit(self.font_small.render(info, True, TEXT), (s(16), s(200)))
        if session.last_combo:
            last = "上家：" + " ".join(card.label() for card in session.last_combo.cards)
            self.screen.blit(self.font_mid.render(last, True, TEXT), (s(16), s(240)))
        self.card_rects = []
        self._draw_player_hand(session.hands[0])
        if session.phase == BIDDING and session.current == 0 and session.mode == "1.0":
            for i, score in enumerate((0, 1, 2, 3)):
                label = "不叫" if score == 0 else f"{score}分"
                self._button(f"bid-{score}", label, pygame.Rect(s(80 + i * 120), s(620), s(100), s(40)))
        elif session.phase == PLAYING and session.current == 0 and session.mode == "1.0":
            self._button("play", "出牌", pygame.Rect(s(280), s(620), s(120), s(40)))
            self._button("pass", "不要", pygame.Rect(s(420), s(620), s(120), s(40)))
        elif session.phase == OVER:
            self._center(session.message, self.font_large, s(400))
            self._button("restart", "再来一局", pygame.Rect(s(300), s(620), s(140), s(40)))
            self._button("menu", "菜单", pygame.Rect(s(460), s(620), s(120), s(40)))
        self._button("menu", "菜单", pygame.Rect(self.window_size[0] - s(100), s(8), s(84), s(28)))

    def _draw_hand(self, hand: list[Card], x: int, y: int, face_up: bool, label: str) -> None:
        self.screen.blit(self.font_small.render(f"{label}  {len(hand)}张", True, TEXT), (x, y))
        for index, card in enumerate(hand[:12]):
            rect = pygame.Rect(x + index * s(28), y + s(24), s(36), s(52))
            if face_up:
                self._draw_card(card, rect, False)
            else:
                pygame.draw.rect(self.screen, (70, 90, 140), rect, border_radius=s(4))

    def _draw_player_hand(self, hand: list[Card]) -> None:
        self.screen.blit(self.font_small.render(f"你  {len(hand)}张", True, TEXT), (s(16), s(430)))
        for index, card in enumerate(hand):
            rect = pygame.Rect(s(16) + index * s(42), s(470) - (s(16) if index in self.selected else 0), s(40), s(64))
            self._draw_card(card, rect, index in self.selected)
            self.card_rects.append((index, rect))

    def _draw_card(self, card: Card, rect: pygame.Rect, selected: bool) -> None:
        pygame.draw.rect(self.screen, CARD_SEL if selected else CARD_BG, rect, border_radius=s(4))
        color = (180, 40, 40) if card.red() else (30, 30, 36)
        text = self.font_small.render(card.label(), True, color)
        self.screen.blit(text, text.get_rect(center=rect.center))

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
