"""pygame-ce 界面：可更换背景、瞄准和自动捕鱼。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from fishing.aim import direction_to
from fishing.fonts import find_chinese_font
from fishing.session import GameSession
from fishing.world import CANNON, HEIGHT, WIDTH

FPS = 60
SCALE = 2


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))
PLAY_SIZE = (s(WIDTH), s(HEIGHT + 40))

MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"

BACKGROUNDS = (
    ("浅海", (36, 110, 150), (20, 70, 110)),
    ("珊瑚湾", (28, 90, 120), (180, 90, 80)),
    ("夜海", (10, 24, 48), (8, 16, 32)),
    ("黄昏洋面", (70, 80, 130), (200, 120, 70)),
)

TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
BG = (28, 32, 42)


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
        pygame.display.set_caption("捕鱼大作战")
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
        self.bg_index = 0
        self.window_size = MENU_SIZE
        self.mouse = (s(WIDTH) // 2, s(80))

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
        if command == "bg":
            self.bg_index = (self.bg_index + 1) % len(BACKGROUNDS)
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
        if event.type == pygame.MOUSEMOTION:
            self.mouse = event.pos
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                self.handle_command("pause" if self.state == PLAYING else "resume")
            elif event.key == pygame.K_b:
                self.handle_command("bg")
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
            if self.state == PLAYING and self.session.mode == "1.0":
                self.session.shoot_at(self._logic_pos(event.pos))

    def update(self) -> None:
        for event in pygame.event.get():
            self.handle_event(event)
        if self.state == PLAYING:
            self.session.tick()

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
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _logic_pos(self, pos: tuple[int, int]) -> tuple[float, float]:
        return (pos[0] / SCALE, (pos[1] - s(40)) / SCALE)

    def _draw_menu(self) -> None:
        self._center("捕鱼大作战", self.font_title, s(56))
        self._center("瞄准游动的鱼，注意提前量", self.font_mid, s(108))
        self._choice_row(
            [("mode-1.0", "1.0 手动", self.mode == "1.0"), ("mode-2.0", "2.0 自动捕鱼", self.mode == "2.0")],
            s(170),
        )
        name = BACKGROUNDS[self.bg_index][0]
        self._center(f"当前背景：{name}", self.font_small, s(240))
        x = (self.window_size[0] - s(220)) // 2
        self._button("bg", "更换背景", pygame.Rect(x, s(270), s(220), s(46)))
        self._button("start", "开始游戏", pygame.Rect(x, s(328), s(220), s(46)))
        self._button("quit", "退出", pygame.Rect(x, s(386), s(220), s(46)))
        self._center(f"最高分 {self.session.best_score}", self.font_small, s(470))
        self._center("手动模式点击开炮    B 换背景    P 暂停", self.font_small, s(530))
        self._center("界面按 2 倍分辨率绘制", self.font_small, s(566))

    def _draw_play(self) -> None:
        name, top, bottom = BACKGROUNDS[self.bg_index]
        self.screen.fill(top)
        pygame.draw.rect(self.screen, bottom, pygame.Rect(0, s(HEIGHT - 50), self.window_size[0], s(90)))
        hud = f"{name}    {self.session.mode}    分数 {self.session.score}    最高 {self.session.best_score}"
        self.screen.blit(self.font_small.render(hud, True, TEXT), (s(16), s(10)))
        for fish in self.session.ocean.fish:
            pygame.draw.circle(
                self.screen,
                fish.color,
                (int(fish.x * SCALE), int(fish.y * SCALE) + s(40)),
                int(fish.radius * SCALE),
            )
        for bullet in self.session.ocean.bullets:
            pygame.draw.circle(
                self.screen,
                (250, 250, 250),
                (int(bullet.x * SCALE), int(bullet.y * SCALE) + s(40)),
                s(5),
            )
        cannon = (int(CANNON[0] * SCALE), int(CANNON[1] * SCALE) + s(40))
        pygame.draw.circle(self.screen, (230, 210, 80), cannon, s(16))
        if self.session.mode == "2.0" and self.session.last_aim:
            aim = self.session.last_aim
            pygame.draw.circle(
                self.screen,
                (255, 120, 120),
                (int(aim[0] * SCALE), int(aim[1] * SCALE) + s(40)),
                s(6),
                width=s(2),
            )
            direction = direction_to(CANNON, aim)
        else:
            logic = self._logic_pos(self.mouse)
            direction = direction_to(CANNON, logic)
        end = (cannon[0] + int(direction[0] * s(36)), cannon[1] + int(direction[1] * s(36)))
        pygame.draw.line(self.screen, TEXT, cannon, end, s(4))
        self._button("bg", "换背景", pygame.Rect(self.window_size[0] - s(120), s(8), s(100), s(28)))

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
