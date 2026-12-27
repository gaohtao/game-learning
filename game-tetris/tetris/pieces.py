"""方块外形、旋转、颜色和随机袋。"""

from __future__ import annotations

from random import Random

CLASSIC = "classic"
EXTENDED = "extended"
MODE_LABELS = {CLASSIC: "经典款", EXTENDED: "扩展款"}

# 经典 7 种四格骨牌。扩展款再加上 18 种单面五格骨牌，合计 25 种。
CLASSIC_SHAPES: dict[str, tuple[tuple[int, int], ...]] = {
    "I": ((0, 0), (0, 1), (0, 2), (0, 3)),
    "O": ((0, 0), (0, 1), (1, 0), (1, 1)),
    "T": ((0, 1), (1, 0), (1, 1), (1, 2)),
    "S": ((0, 1), (0, 2), (1, 0), (1, 1)),
    "Z": ((0, 0), (0, 1), (1, 1), (1, 2)),
    "J": ((0, 0), (1, 0), (1, 1), (1, 2)),
    "L": ((0, 2), (1, 0), (1, 1), (1, 2)),
}

PENTOMINO_SHAPES: dict[str, tuple[tuple[int, int], ...]] = {
    "F": ((0, 1), (0, 2), (1, 0), (1, 1), (2, 1)),
    "F'": ((0, 0), (0, 1), (1, 1), (1, 2), (2, 1)),
    "I5": ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4)),
    "L5": ((0, 0), (1, 0), (2, 0), (3, 0), (3, 1)),
    "L5'": ((0, 1), (1, 1), (2, 1), (3, 0), (3, 1)),
    "N": ((0, 1), (1, 0), (1, 1), (2, 0), (3, 0)),
    "N'": ((0, 0), (1, 0), (1, 1), (2, 1), (3, 1)),
    "P": ((0, 0), (0, 1), (1, 0), (1, 1), (2, 0)),
    "P'": ((0, 0), (0, 1), (1, 0), (1, 1), (2, 1)),
    "T5": ((0, 0), (0, 1), (0, 2), (1, 1), (2, 1)),
    "U": ((0, 0), (0, 2), (1, 0), (1, 1), (1, 2)),
    "V": ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2)),
    "W": ((0, 0), (1, 0), (1, 1), (2, 1), (2, 2)),
    "X": ((0, 1), (1, 0), (1, 1), (1, 2), (2, 1)),
    "Y": ((0, 1), (1, 0), (1, 1), (2, 1), (3, 1)),
    "Y'": ((0, 0), (1, 0), (1, 1), (2, 0), (3, 0)),
    "Z5": ((0, 0), (0, 1), (1, 1), (2, 1), (2, 2)),
    "Z5'": ((0, 1), (0, 2), (1, 1), (2, 0), (2, 1)),
}

CLASSIC_COLORS = {
    "I": (80, 200, 220),
    "O": (240, 210, 70),
    "T": (180, 110, 210),
    "S": (110, 200, 110),
    "Z": (220, 90, 90),
    "J": (80, 120, 220),
    "L": (230, 150, 70),
}

EXTENDED_COLORS = {
    "F": (236, 112, 99),
    "F'": (241, 148, 138),
    "I5": (93, 173, 226),
    "L5": (88, 214, 141),
    "L5'": (125, 206, 160),
    "N": (245, 176, 65),
    "N'": (248, 196, 113),
    "P": (175, 122, 197),
    "P'": (195, 155, 211),
    "T5": (72, 201, 176),
    "U": (84, 153, 199),
    "V": (236, 112, 99),
    "W": (243, 156, 18),
    "X": (155, 89, 182),
    "Y": (52, 152, 219),
    "Y'": (41, 128, 185),
    "Z5": (231, 76, 60),
    "Z5'": (192, 57, 43),
}

PIECE_COLORS = {**CLASSIC_COLORS, **EXTENDED_COLORS}
ALL_SHAPES = {**CLASSIC_SHAPES, **PENTOMINO_SHAPES}


def normalize(cells: tuple[tuple[int, int], ...] | list[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    min_row = min(row for row, _col in cells)
    min_col = min(col for _row, col in cells)
    shifted = tuple(sorted((row - min_row, col - min_col) for row, col in cells))
    return shifted


def rotate_cells(cells: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    return normalize([(col, -row) for row, col in cells])


def unique_rotations(cells: tuple[tuple[int, int], ...]) -> tuple[tuple[tuple[int, int], ...], ...]:
    seen: list[tuple[tuple[int, int], ...]] = []
    current = normalize(cells)
    for _ in range(4):
        if current not in seen:
            seen.append(current)
        current = rotate_cells(current)
    return tuple(seen)


ROTATIONS: dict[str, tuple[tuple[tuple[int, int], ...], ...]] = {
    name: unique_rotations(shape) for name, shape in ALL_SHAPES.items()
}


def piece_ids(mode: str) -> tuple[str, ...]:
    if mode == CLASSIC:
        return tuple(CLASSIC_SHAPES)
    if mode == EXTENDED:
        return tuple(ALL_SHAPES)
    raise ValueError(f"未知模式: {mode}")


def cells_of(piece_id: str, rotation: int) -> tuple[tuple[int, int], ...]:
    rotations = ROTATIONS[piece_id]
    return rotations[rotation % len(rotations)]


def piece_width(piece_id: str, rotation: int) -> int:
    cells = cells_of(piece_id, rotation)
    return max(col for _row, col in cells) + 1


def piece_height(piece_id: str, rotation: int) -> int:
    cells = cells_of(piece_id, rotation)
    return max(row for row, _col in cells) + 1


class BagRandomizer:
    def __init__(self, mode: str, rng: Random | None = None) -> None:
        self.mode = mode
        self.rng = rng or Random()
        self.queue: list[str] = []

    def next_id(self) -> str:
        if not self.queue:
            self.queue = list(piece_ids(self.mode))
            self.rng.shuffle(self.queue)
        return self.queue.pop()
