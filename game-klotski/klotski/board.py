"""华容道棋盘：棋子、占位、移动、胜负和坐标映射。"""

from __future__ import annotations

from dataclasses import dataclass

ROWS = 5
COLS = 4
GOAL_ROW = 3
GOAL_COL = 1
DIRECTIONS = ("up", "down", "left", "right")
DELTA = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}
DIRECTION_LABELS = {"up": "上", "down": "下", "left": "左", "right": "右"}

# 经典棋子编号。竖将和兵外形相同，搜索时按同类棋子归并状态。
CAOCAO = 1
GUANYU = 2
GENERALS = (3, 4, 5, 6)
SOLDIERS = (7, 8, 9, 10)

PIECE_NAMES = {
    1: "曹操",
    2: "关羽",
    3: "张飞",
    4: "赵云",
    5: "马超",
    6: "黄忠",
    7: "兵",
    8: "兵",
    9: "兵",
    10: "兵",
}
PIECE_SHAPES = {
    1: (2, 2),
    2: (1, 2),
    3: (2, 1),
    4: (2, 1),
    5: (2, 1),
    6: (2, 1),
    7: (1, 1),
    8: (1, 1),
    9: (1, 1),
    10: (1, 1),
}
CHAR_TO_ID = {
    "C": 1,
    "G": 2,
    "A": 3,
    "B": 4,
    "D": 5,
    "E": 6,
    "1": 7,
    "2": 8,
    "3": 9,
    "4": 10,
}
OFFSETS = {
    pid: tuple((d_row, d_col) for d_row in range(height) for d_col in range(width))
    for pid, (height, width) in PIECE_SHAPES.items()
}


@dataclass(frozen=True)
class Piece:
    pid: int
    row: int
    col: int

    @property
    def height(self) -> int:
        return PIECE_SHAPES[self.pid][0]

    @property
    def width(self) -> int:
        return PIECE_SHAPES[self.pid][1]

    @property
    def name(self) -> str:
        return PIECE_NAMES[self.pid]

    def cells(self) -> list[tuple[int, int]]:
        return [(self.row + d_row, self.col + d_col) for d_row, d_col in OFFSETS[self.pid]]


State = tuple[tuple[int, int], ...]


def parse_layout(name: str, lines: tuple[str, ...] | list[str]) -> State:
    if len(lines) != ROWS or any(len(line) != COLS for line in lines):
        raise ValueError(f"开局尺寸必须是 {ROWS}x{COLS}: {name}")
    found: dict[int, list[tuple[int, int]]] = {pid: [] for pid in PIECE_SHAPES}
    empty = 0
    for row, line in enumerate(lines):
        for col, char in enumerate(line):
            if char == ".":
                empty += 1
                continue
            if char not in CHAR_TO_ID:
                raise ValueError(f"未知棋子字符 {char!r}: {name}")
            found[CHAR_TO_ID[char]].append((row, col))
    if empty != 2:
        raise ValueError(f"开局必须恰好两个空格: {name}")
    pieces: list[Piece] = []
    for pid, cells in found.items():
        height, width = PIECE_SHAPES[pid]
        if len(cells) != height * width:
            raise ValueError(f"棋子 {PIECE_NAMES[pid]} 格子数不对: {name}")
        row = min(item[0] for item in cells)
        col = min(item[1] for item in cells)
        piece = Piece(pid, row, col)
        if sorted(piece.cells()) != sorted(cells):
            raise ValueError(f"棋子 {PIECE_NAMES[pid]} 形状不对: {name}")
        pieces.append(piece)
    return state_from_pieces(pieces)


def state_from_pieces(pieces: list[Piece] | tuple[Piece, ...]) -> State:
    ordered = sorted(pieces, key=lambda piece: piece.pid)
    return tuple((piece.row, piece.col) for piece in ordered)


def pieces_from_state(state: State) -> list[Piece]:
    return [Piece(pid, row, col) for pid, (row, col) in enumerate(state, start=1)]


def occupancy(state: State) -> list[list[int]]:
    grid = [[0] * COLS for _ in range(ROWS)]
    for pid, (base_row, base_col) in enumerate(state, start=1):
        for d_row, d_col in OFFSETS[pid]:
            row = base_row + d_row
            col = base_col + d_col
            if not (0 <= row < ROWS and 0 <= col < COLS):
                raise ValueError("棋子越界")
            if grid[row][col] != 0:
                raise ValueError("棋子重叠")
            grid[row][col] = pid
    return grid


def is_won(state: State) -> bool:
    row, col = state[CAOCAO - 1]
    return row == GOAL_ROW and col == GOAL_COL


def can_move(state: State, pid: int, direction: str) -> bool:
    if direction not in DELTA:
        raise ValueError(f"未知方向: {direction}")
    row, col = state[pid - 1]
    return _pid_can_move(occupancy(state), pid, row, col, direction)


def _pid_can_move(grid: list[list[int]], pid: int, row: int, col: int, direction: str) -> bool:
    d_row, d_col = DELTA[direction]
    offsets = OFFSETS[pid]
    for off_row, off_col in offsets:
        grid[row + off_row][col + off_col] = 0
    blocked = False
    next_row = row + d_row
    next_col = col + d_col
    for off_row, off_col in offsets:
        cell_row = next_row + off_row
        cell_col = next_col + off_col
        if not (0 <= cell_row < ROWS and 0 <= cell_col < COLS) or grid[cell_row][cell_col] != 0:
            blocked = True
            break
    for off_row, off_col in offsets:
        grid[row + off_row][col + off_col] = pid
    return not blocked


def apply_move(state: State, pid: int, direction: str) -> State:
    if not can_move(state, pid, direction):
        raise ValueError("非法移动")
    d_row, d_col = DELTA[direction]
    row, col = state[pid - 1]
    moved = list(state)
    moved[pid - 1] = (row + d_row, col + d_col)
    return tuple(moved)


def legal_moves(state: State) -> list[tuple[int, str]]:
    grid = occupancy(state)
    moves: list[tuple[int, str]] = []
    for pid, (row, col) in enumerate(state, start=1):
        for direction in DIRECTIONS:
            if _pid_can_move(grid, pid, row, col, direction):
                moves.append((pid, direction))
    return moves


def canonical(state: State) -> tuple:
    cao = state[CAOCAO - 1]
    guan = state[GUANYU - 1]
    generals = tuple(sorted(state[pid - 1] for pid in GENERALS))
    soldiers = tuple(sorted(state[pid - 1] for pid in SOLDIERS))
    return (cao, guan, generals, soldiers)


def piece_at(state: State, row: int, col: int) -> int:
    return occupancy(state)[row][col]


def cell_from_pixel(
    x: int,
    y: int,
    origin_x: int,
    origin_y: int,
    cell: int,
) -> tuple[int, int] | None:
    if cell <= 0:
        return None
    col = (x - origin_x) // cell
    row = (y - origin_y) // cell
    if 0 <= row < ROWS and 0 <= col < COLS:
        return row, col
    return None
