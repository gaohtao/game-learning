"""pygame-ce 界面：滚动战场、关卡和随时切换的自动模式。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from thunder.fonts import find_chinese_font
from thunder.session import GameSession
from thunder.world import HEIGHT, WIDTH

FPS = 60
SCALE = 2


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))
PLAY_SIZE = (s(WIDTH), s(HEIGHT + 40))

MENU = "MENU"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
OVER = "OVER"
WON = "WON"

BG = (18, 22, 34)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
PLAYER_COLOR = (90, 200, 255)
ENEMY_COLOR = (230, 90, 90)
BOSS_COLOR = (240, 160, 70)
P_COLOR = (80, 220, 140)
B_COLOR = (240, 210, 80)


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
        pygame.display.set_caption("雷霆战机")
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
        self.keys_bomb = False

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
        elif command == "auto":
            if self.state == PLAYING:
                self.session.toggle_auto()

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.quit()
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                self.handle_command("pause" if self.state == PLAYING else "resume")
            elif event.key == pygame.K_a:
                self.handle_command("auto")
            elif event.key == pygame.K_b:
                self.keys_bomb = True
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
        if self.state != PLAYING:
            return
        dx = dy = 0.0
        bomb = self.keys_bomb
        self.keys_bomb = False
        if not self.session.auto:
            pressed = pygame.key.get_pressed()
            if pressed[pygame.K_LEFT]:
                dx -= 3.6
            if pressed[pygame.K_RIGHT]:
                dx += 3.6
            if pressed[pygame.K_UP]:
                dy -= 3.2
            if pressed[pygame.K_DOWN]:
                dy += 3.2
        self.session.tick(dx, dy, bomb)
        if self.session.battle.failed:
            self.state = OVER
        elif self.session.won():
            self.state = WON

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        else:
            self._draw_play()
            if self.state == PAUSED:
                self._center("已暂停", self.font_large, s(220))
                self._button("resume", "继续", pygame.Rect(self.window_size[0] // 2 - s(110), s(270), s(220), s(42)))
                self._button("menu", "菜单", pygame.Rect(self.window_size[0] // 2 - s(110), s(322), s(220), s(42)))
            elif self.state == OVER:
                self._center("战机被击落", self.font_large, s(220))
                self._button("restart", "重新开始", pygame.Rect(self.window_size[0] // 2 - s(110), s(270), s(220), s(42)))
                self._button("menu", "菜单", pygame.Rect(self.window_size[0] // 2 - s(110), s(322), s(220), s(42)))
            elif self.state == WON:
                self._center("五关全部通过", self.font_large, s(220))
                self._button("restart", "再来一局", pygame.Rect(self.window_size[0] // 2 - s(110), s(270), s(220), s(42)))
                self._button("menu", "菜单", pygame.Rect(self.window_size[0] // 2 - s(110), s(322), s(220), s(42)))
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _draw_menu(self) -> None:
        self._center("雷霆战机", self.font_title, s(56))
        self._center("五关推进，每关一名 Boss", self.font_mid, s(108))
        self._choice_row(
            [("mode-1.0", "1.0 手动", self.mode == "1.0"), ("mode-2.0", "2.0 自动", self.mode == "2.0")],
            s(170),
        )
        x = (self.window_size[0] - s(220)) // 2
        self._button("start", "开始游戏", pygame.Rect(x, s(250), s(220), s(46)))
        self._button("quit", "退出", pygame.Rect(x, s(308), s(220), s(46)))
        self._center(f"最高分 {self.session.best_score}    最高关卡 {self.session.best_level}", self.font_small, s(400))
        self._center("方向键移动    B 炸弹    A 切换自动    P 暂停", self.font_small, s(470))
        self._center("吃到 P 升级火力，吃到 B 增加炸弹", self.font_small, s(506))
        self._center("界面按 2 倍分辨率绘制", self.font_small, s(542))

    def _draw_play(self) -> None:
        battle = self.session.battle
        self._draw_scroll(battle.scroll, battle.level)
        hud_y = s(HEIGHT)
        pygame.draw.rect(self.screen, (24, 28, 40), pygame.Rect(0, hud_y, self.window_size[0], s(40)))
        player = battle.player
        mode = "自动" if self.session.auto else "手动"
        hud = (
            f"第{battle.level}关 {self.session.level_name()}  {mode}  "
            f"分数 {battle.score}  生命 {player.lives}  火力 {player.weapon}  炸弹 {player.bombs}"
        )
        self.screen.blit(self.font_small.render(hud, True, TEXT), (s(12), hud_y + s(8)))
        for item in battle.items:
            color = P_COLOR if item.kind == "P" else B_COLOR
            rect = pygame.Rect(int(item.x * SCALE), int(item.y * SCALE), s(int(item.w)), s(int(item.h)))
            pygame.draw.rect(self.screen, color, rect, border_radius=s(4))
            self.screen.blit(self.font_small.render(item.kind, True, (20, 24, 32)), (rect.x + s(3), rect.y - s(2)))
        for enemy in battle.enemies:
            pygame.draw.rect(
                self.screen,
                ENEMY_COLOR,
                pygame.Rect(int(enemy.x * SCALE), int(enemy.y * SCALE), s(int(enemy.w)), s(int(enemy.h))),
                border_radius=s(4),
            )
        if battle.boss and battle.boss.alive:
            boss = battle.boss
            pygame.draw.rect(
                self.screen,
                BOSS_COLOR,
                pygame.Rect(int(boss.x * SCALE), int(boss.y * SCALE), s(int(boss.w)), s(int(boss.h))),
                border_radius=s(6),
            )
            ratio = max(0.0, boss.hp / boss.max_hp)
            pygame.draw.rect(self.screen, (60, 60, 70), pygame.Rect(s(80), s(12), s(320), s(12)))
            pygame.draw.rect(self.screen, (240, 90, 90), pygame.Rect(s(80), s(12), int(s(320) * ratio), s(12)))
            self.screen.blit(self.font_small.render(boss.name, True, TEXT), (s(80), s(26)))
        for bullet in battle.bullets:
            color = (180, 230, 255) if bullet.friendly else (255, 210, 90)
            pygame.draw.rect(
                self.screen,
                color,
                pygame.Rect(int(bullet.x * SCALE), int(bullet.y * SCALE), s(int(bullet.w)), s(int(bullet.h))),
            )
        if player.alive and (player.invincible == 0 or player.invincible % 8 < 5):
            pygame.draw.polygon(
                self.screen,
                PLAYER_COLOR,
                [
                    (int((player.x + player.w / 2) * SCALE), int(player.y * SCALE)),
                    (int(player.x * SCALE), int((player.y + player.h) * SCALE)),
                    (int((player.x + player.w) * SCALE), int((player.y + player.h) * SCALE)),
                ],
            )
        if self.session.level_banner > 0:
            self._center(f"第 {battle.level} 关  {self.session.level_name()}", self.font_large, s(200))
        self._button("auto", "切换自动", pygame.Rect(self.window_size[0] - s(120), s(8), s(108), s(28)))

    def _draw_scroll(self, scroll: float, level: int) -> None:
        top = (16 + level * 6, 24 + level * 4, 48 + level * 8)
        self.screen.fill(top)
        band = 48
        offset = int(scroll) % band
        y = -band + offset
        shade = (28 + level * 4, 40 + level * 3, 70 + level * 5)
        while y < HEIGHT:
            pygame.draw.rect(self.screen, shade, pygame.Rect(0, int(y * SCALE), self.window_size[0], s(10)))
            y += band
        for i in range(18):
            sx = (i * 97 + level * 13) % WIDTH
            sy = (i * 53 + int(scroll * (1 + i % 3))) % HEIGHT
            pygame.draw.circle(self.screen, (200, 210, 230), (int(sx * SCALE), int(sy * SCALE)), s(2))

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
