"""pygame-ce 界面：分层绘图、状态机和中文菜单。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from tank.fonts import find_chinese_font
from tank.levels import LEVEL_COUNT, level_name
from tank.session import MODE_LABELS, MODES, GameSession
from tank.world import BASE, BRICK, GRASS, STEEL, TILE, WATER

FPS = 60
SCALE = 2


def s(value: int) -> int:
    return value * SCALE


MENU_SIZE = (s(800), s(780))
PLAY_SIZE = (s(720), s(520))

MENU = "MENU"
SELECT = "SELECT"
PLAYING = "PLAYING"
PAUSED = "PAUSED"
CLEARED = "CLEARED"
OVER = "OVER"
WON = "WON"

BG = (28, 32, 42)
TEXT = (236, 239, 244)
BUTTON = (76, 86, 106)
BUTTON_ACTIVE = (94, 129, 172)
PANEL = (42, 48, 62)
GROUND = (46, 52, 40)
BRICK_COLOR = (176, 96, 64)
STEEL_COLOR = (160, 168, 180)
WATER_COLOR = (64, 120, 180)
GRASS_COLOR = (70, 140, 70)
BASE_COLOR = (220, 190, 80)
PLAYER_COLOR = (230, 210, 80)
ENEMY_COLOR = (200, 80, 80)
BULLET_COLOR = (250, 250, 250)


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
        pygame.display.set_caption("坦克大战")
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
        self.level_index = 1
        self.mode = "1.0"
        self.window_size = MENU_SIZE
        self.keys_dir: str | None = None
        self.shooting = False
        self.origin_x = s(24)
        self.origin_y = s(56)

    def start_game(self) -> None:
        self.session.start(self.level_index, self.mode)
        self.state = PLAYING
        self._set_window(PLAY_SIZE)

    def quit(self) -> None:
        self.running = False

    def handle_command(self, command: str) -> None:
        if command.startswith("level-"):
            self.level_index = int(command.split("-", 1)[1])
            self.start_game()
            return
        if command.startswith("mode-"):
            self.mode = command.split("-", 1)[1]
            return
        if command == "start":
            self.start_game()
        elif command == "select":
            self.state = SELECT
            self._set_window(MENU_SIZE)
        elif command == "pause":
            if self.state == PLAYING:
                self.state = PAUSED
        elif command == "resume":
            if self.state == PAUSED:
                self.state = PLAYING
        elif command == "restart":
            if self.state != MENU:
                self.start_game()
        elif command == "next":
            if self.session.next_level():
                self.level_index = self.session.level_index
                self.state = PLAYING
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
            self._handle_key(event.key, True)
            return
        if event.type == pygame.KEYUP:
            self._handle_key(event.key, False)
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
        pressed = pygame.key.get_pressed()
        direction = None
        if pressed[pygame.K_UP] or pressed[pygame.K_w]:
            direction = "up"
        elif pressed[pygame.K_DOWN] or pressed[pygame.K_s]:
            direction = "down"
        elif pressed[pygame.K_LEFT] or pressed[pygame.K_a]:
            direction = "left"
        elif pressed[pygame.K_RIGHT] or pressed[pygame.K_d]:
            direction = "right"
        shooting = pressed[pygame.K_SPACE]
        self.session.tick(direction, shooting)
        if self.session.lost:
            self.state = OVER
        elif self.session.won:
            self.state = WON
        elif self.session.level_cleared:
            self.state = CLEARED

    def draw(self) -> None:
        self.screen.fill(BG)
        self.buttons = []
        if self.state == MENU:
            self._draw_menu()
        elif self.state == SELECT:
            self._draw_select()
        else:
            self._draw_layers()
            if self.state == PAUSED:
                self._overlay("已暂停", [("resume", "继续"), ("restart", "重开"), ("menu", "菜单")])
            elif self.state == CLEARED:
                actions = [("next", "下一关"), ("menu", "菜单")] if self.session.level_index < LEVEL_COUNT else [("menu", "菜单")]
                self._overlay("本关通过", actions)
            elif self.state == OVER:
                self._overlay("战斗失败", [("restart", "重开"), ("menu", "菜单")])
            elif self.state == WON:
                self._overlay("全部关卡通关", [("restart", "重开"), ("menu", "菜单")])
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()

    def _handle_key(self, key: int, down: bool) -> None:
        if not down:
            return
        if key == pygame.K_p:
            self.handle_command("pause" if self.state == PLAYING else "resume")
        elif key == pygame.K_r:
            self.handle_command("restart")
        elif key == pygame.K_n and self.state == CLEARED:
            self.handle_command("next")
        elif key == pygame.K_ESCAPE:
            if self.state == PLAYING:
                self.handle_command("pause")
            elif self.state == MENU:
                self.quit()
            else:
                self.handle_command("menu")

    def _draw_menu(self) -> None:
        self._center("坦克大战", self.font_title, s(56))
        self._center("保卫基地，消灭全部敌军", self.font_mid, s(108))
        self._center("模式", self.font_small, s(156))
        self._choice_row([(f"mode-{mode}", MODE_LABELS[mode], self.mode == mode) for mode in MODES], s(176), s(180))
        x = (self.window_size[0] - s(220)) // 2
        self._button("start", "开始游戏", pygame.Rect(x, s(260), s(220), s(46)))
        self._button("select", "选择关卡", pygame.Rect(x, s(318), s(220), s(46)))
        self._button("quit", "退出", pygame.Rect(x, s(376), s(220), s(46)))
        self._center(
            f"当前关卡 {self.level_index}  {level_name(self.level_index)}    最高分 {self.session.records.get('best_score', 0)}",
            self.font_small,
            s(460),
        )
        self._center("1.0 方向键移动，空格射击    2.0/3.0 自动作战    P暂停", self.font_small, s(520))
        self._center("界面按 2 倍分辨率绘制", self.font_small, s(556))

    def _draw_select(self) -> None:
        self._center("选择关卡", self.font_title, s(56))
        width, height, gap = s(140), s(70), s(16)
        cols = 5
        total = cols * width + (cols - 1) * gap
        left = (self.window_size[0] - total) // 2
        for index in range(1, LEVEL_COUNT + 1):
            row, col = divmod(index - 1, cols)
            rect = pygame.Rect(left + col * (width + gap), s(140) + row * (height + gap), width, height)
            pygame.draw.rect(self.screen, BUTTON, rect, border_radius=s(6))
            label = self.font_mid.render(str(index), True, TEXT)
            name = self.font_small.render(level_name(index), True, TEXT)
            self.screen.blit(label, label.get_rect(center=(rect.centerx, rect.centery - s(12))))
            self.screen.blit(name, name.get_rect(center=(rect.centerx, rect.centery + s(14))))
            self.buttons.append(Button(f"level-{index}", str(index), rect))
        self._button("menu", "返回菜单", pygame.Rect((self.window_size[0] - s(200)) // 2, s(640), s(200), s(46)))

    def _draw_layers(self) -> None:
        world = self.session.world
        tile = s(TILE)
        # 第 1 层：地面
        for row in range(world.rows):
            for col in range(world.cols):
                rect = pygame.Rect(self.origin_x + col * tile, self.origin_y + row * tile, tile, tile)
                pygame.draw.rect(self.screen, GROUND, rect)
        # 第 2 层：地形，草先不画
        for row in range(world.rows):
            for col in range(world.cols):
                tile_id = world.tiles[row][col]
                rect = pygame.Rect(self.origin_x + col * tile, self.origin_y + row * tile, tile - 1, tile - 1)
                if tile_id == BRICK:
                    pygame.draw.rect(self.screen, BRICK_COLOR, rect)
                elif tile_id == STEEL:
                    pygame.draw.rect(self.screen, STEEL_COLOR, rect)
                elif tile_id == WATER:
                    pygame.draw.rect(self.screen, WATER_COLOR, rect)
                elif tile_id == BASE:
                    pygame.draw.rect(self.screen, BASE_COLOR, rect)
        # 第 3 层：坦克和子弹
        self._draw_tank(world.player, PLAYER_COLOR, tile)
        for enemy in world.enemies:
            self._draw_tank(enemy, ENEMY_COLOR, tile)
        for bullet in world.bullets:
            rect = pygame.Rect(
                self.origin_x + bullet.x * SCALE,
                self.origin_y + bullet.y * SCALE,
                bullet.rect[2] * SCALE,
                bullet.rect[3] * SCALE,
            )
            pygame.draw.rect(self.screen, BULLET_COLOR, rect)
        # 第 4 层：草丛覆盖，坦克可以藏在草下
        for row in range(world.rows):
            for col in range(world.cols):
                if world.tiles[row][col] == GRASS:
                    rect = pygame.Rect(self.origin_x + col * tile, self.origin_y + row * tile, tile - 1, tile - 1)
                    pygame.draw.rect(self.screen, GRASS_COLOR, rect)
        # 第 5 层：抬头显示
        hud = (
            f"第 {self.session.level_index} 关 {self.session.current_name()}    "
            f"{MODE_LABELS[self.session.mode]}    生命 {self.session.lives}    "
            f"分数 {self.session.score}    剩余敌军 {world.remaining_enemies + len(world.enemies)}"
        )
        text = self.font_small.render(hud, True, TEXT)
        self.screen.blit(text, (s(24), s(18)))

    def _draw_tank(self, tank, color, tile: int) -> None:
        if not tank.alive:
            return
        rect = pygame.Rect(
            self.origin_x + tank.x * SCALE,
            self.origin_y + tank.y * SCALE,
            (TILE - 4) * SCALE,
            (TILE - 4) * SCALE,
        )
        pygame.draw.rect(self.screen, color, rect, border_radius=s(4))
        cx, cy = rect.center
        barrel = {
            "up": (cx, rect.top),
            "down": (cx, rect.bottom),
            "left": (rect.left, cy),
            "right": (rect.right, cy),
        }[tank.direction]
        pygame.draw.line(self.screen, TEXT, (cx, cy), barrel, s(3))

    def _overlay(self, title: str, actions: list[tuple[str, str]]) -> None:
        veil = pygame.Surface(self.window_size, pygame.SRCALPHA)
        veil.fill((18, 20, 28, 190))
        self.screen.blit(veil, (0, 0))
        self._center(title, self.font_large, s(180))
        for index, (name, label) in enumerate(actions):
            self._button(name, label, pygame.Rect(self.window_size[0] // 2 - s(110), s(240) + index * s(52), s(220), s(42)))

    def _choice_row(self, items, top: int, width: int) -> None:
        gap = s(12)
        total = len(items) * width + (len(items) - 1) * gap
        left = (self.window_size[0] - total) // 2
        for index, (name, label, active) in enumerate(items):
            rect = pygame.Rect(left + index * (width + gap), top, width, s(42))
            pygame.draw.rect(self.screen, BUTTON_ACTIVE if active else BUTTON, rect, border_radius=s(6))
            text = self.font_small.render(label, True, TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))
            self.buttons.append(Button(name, label, rect))

    def _button(self, name: str, label: str, rect: pygame.Rect) -> None:
        pygame.draw.rect(self.screen, BUTTON, rect, border_radius=s(6))
        text = self.font_mid.render(label, True, TEXT)
        self.screen.blit(text, text.get_rect(center=rect.center))
        self.buttons.append(Button(name, label, rect))

    def _center(self, text: str, font: pygame.font.Font, y: int) -> None:
        surface = font.render(text, True, TEXT)
        self.screen.blit(surface, surface.get_rect(center=(self.window_size[0] // 2, y)))

    def _set_window(self, size: tuple[int, int]) -> None:
        self.window_size = size
        self.screen = pygame.display.set_mode(size)
