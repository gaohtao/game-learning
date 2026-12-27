"""推箱子棋盘：关卡解析、移动推箱、胜负判断和坐标映射。"""

from __future__ import annotations

from dataclasses import dataclass

DIRECTIONS = ("up", "down", "left", "right")
DELTA = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}
DIRECTION_LABELS = {"up": "上", "down": "下", "left": "左", "right": "右"}

WALL = "#"
FLOOR = " "
TARGET = "."
BOX = "$"
BOX_ON_TARGET = "*"
PLAYER = "@"
PLAYER_ON_TARGET = "+"


@dataclass(frozen=True)
class LevelMap:
    name: str
    rows: int
    cols: int
    walls: frozenset[tuple[int, int]]
    targets: frozenset[tuple[int, int]]
    boxes: frozenset[tuple[int, int]]
    player: tuple[int, int]
    grid: tuple[tuple[str, ...], ...]


def parse_level(name: str, lines: list[str] | tuple[str, ...]) -> LevelMap:
    raw = [line.rstrip("\n") for line in lines if line.strip("\n") != ""]
    if not raw:
        raise ValueError(f"关卡为空: {name}")
    cols = max(len(line) for line in raw)
    padded = [line.ljust(cols) for line in raw]
    walls: set[tuple[int, int]] = set()
    targets: set[tuple[int, int]] = set()
    boxes: set[tuple[int, int]] = set()
    player: tuple[int, int] | None = None
    grid: list[tuple[str, ...]] = []

    for row, line in enumerate(padded):
        cells: list[str] = []
        for col, char in enumerate(line):
            if char == WALL:
                walls.add((row, col))
                cells.append(WALL)
            elif char == TARGET:
                targets.add((row, col))
                cells.append(TARGET)
            elif char == BOX:
                boxes.add((row, col))
                cells.append(FLOOR)
            elif char == BOX_ON_TARGET:
                boxes.add((row, col))
                targets.add((row, col))
                cells.append(TARGET)
            elif char == PLAYER:
                if player is not None:
                    raise ValueError(f"关卡有多个玩家: {name}")
                player = (row, col)
                cells.append(FLOOR)
            elif char == PLAYER_ON_TARGET:
                if player is not None:
                    raise ValueError(f"关卡有多个玩家: {name}")
                player = (row, col)
                targets.add((row, col))
                cells.append(TARGET)
            elif char == FLOOR:
                cells.append(FLOOR)
            else:
                raise ValueError(f"关卡含未知字符 {char!r}: {name}")
        grid.append(tuple(cells))

    if player is None:
        raise ValueError(f"关卡缺少玩家: {name}")
    if not boxes:
        raise ValueError(f"关卡缺少箱子: {name}")
    if len(boxes) != len(targets):
        raise ValueError(f"箱子数与目标数不一致: {name}")
    if player in walls or any(box in walls for box in boxes):
        raise ValueError(f"玩家或箱子落在墙上: {name}")

    return LevelMap(
        name=name,
        rows=len(padded),
        cols=cols,
        walls=frozenset(walls),
        targets=frozenset(targets),
        boxes=frozenset(boxes),
        player=player,
        grid=tuple(grid),
    )


def in_bounds(level: LevelMap, row: int, col: int) -> bool:
    return 0 <= row < level.rows and 0 <= col < level.cols


def is_wall(level: LevelMap, row: int, col: int) -> bool:
    return (not in_bounds(level, row, col)) or (row, col) in level.walls


def try_move(
    level: LevelMap,
    player: tuple[int, int],
    boxes: frozenset[tuple[int, int]],
    direction: str,
) -> tuple[tuple[int, int], frozenset[tuple[int, int]], bool] | None:
    if direction not in DELTA:
        raise ValueError(f"未知方向: {direction}")
    d_row, d_col = DELTA[direction]
    next_row = player[0] + d_row
    next_col = player[1] + d_col
    if is_wall(level, next_row, next_col):
        return None
    next_pos = (next_row, next_col)
    if next_pos not in boxes:
        return next_pos, boxes, False
    box_row = next_row + d_row
    box_col = next_col + d_col
    if is_wall(level, box_row, box_col) or (box_row, box_col) in boxes:
        return None
    moved = set(boxes)
    moved.remove(next_pos)
    moved.add((box_row, box_col))
    return next_pos, frozenset(moved), True


def is_won(level: LevelMap, boxes: frozenset[tuple[int, int]]) -> bool:
    return boxes == level.targets


def is_corner_deadlock(
    level: LevelMap,
    boxes: frozenset[tuple[int, int]],
) -> bool:
    for row, col in boxes:
        if (row, col) in level.targets:
            continue
        vertical = is_wall(level, row - 1, col) or is_wall(level, row + 1, col)
        horizontal = is_wall(level, row, col - 1) or is_wall(level, row, col + 1)
        if vertical and horizontal:
            return True
    return False


def cell_from_pixel(
    x: int,
    y: int,
    origin_x: int,
    origin_y: int,
    cell: int,
    rows: int,
    cols: int,
) -> tuple[int, int] | None:
    if cell <= 0:
        return None
    col = (x - origin_x) // cell
    row = (y - origin_y) // cell
    if 0 <= row < rows and 0 <= col < cols:
        return row, col
    return None
