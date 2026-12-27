"""扫雷棋盘：二维数组、八邻域映射、布雷、翻开与递归展开。"""

from __future__ import annotations

import random
from typing import Callable, Iterable

SIZE_SPECS = {
    "small": (9, 9),
    "medium": (16, 16),
    "large": (16, 30),
}
MINE_COUNTS = {
    ("small", "low"): 10,
    ("small", "medium"): 13,
    ("small", "high"): 17,
    ("medium", "low"): 31,
    ("medium", "medium"): 40,
    ("medium", "high"): 54,
    ("large", "low"): 58,
    ("large", "medium"): 77,
    ("large", "high"): 99,
}
SIZE_LABELS = {"small": "小", "medium": "中", "large": "大"}
DIFFICULTY_LABELS = {"low": "低", "medium": "中", "high": "高"}
DIFFICULTY_FACTOR = {"low": 1, "medium": 2, "high": 3}
SIZE_FACTOR = {"small": 1, "medium": 2, "large": 3}

# 八邻域方向偏移：棋盘映射时用 (行增量, 列增量) 访问周围格子。
NEIGHBOR_OFFSETS = (
    (-1, -1),
    (-1, 0),
    (-1, 1),
    (0, -1),
    (0, 1),
    (1, -1),
    (1, 0),
    (1, 1),
)

RngSample = Callable[[list[tuple[int, int]], int], list[tuple[int, int]]]


def board_shape(size: str) -> tuple[int, int]:
    if size not in SIZE_SPECS:
        raise ValueError(f"未知棋盘: {size}")
    return SIZE_SPECS[size]


def mine_count_for(size: str, difficulty: str) -> int:
    try:
        return MINE_COUNTS[(size, difficulty)]
    except KeyError as exc:
        raise ValueError(f"未知组合: {size}-{difficulty}") from exc


def empty_grid(rows: int, cols: int, fill: object) -> list[list]:
    return [[fill for _ in range(cols)] for _ in range(rows)]


def clone_grid(grid: list[list]) -> list[list]:
    return [row[:] for row in grid]


def in_bounds(rows: int, cols: int, row: int, col: int) -> bool:
    return 0 <= row < rows and 0 <= col < cols


def neighbors(rows: int, cols: int, row: int, col: int) -> list[tuple[int, int]]:
    result: list[tuple[int, int]] = []
    for d_row, d_col in NEIGHBOR_OFFSETS:
        next_row = row + d_row
        next_col = col + d_col
        if in_bounds(rows, cols, next_row, next_col):
            result.append((next_row, next_col))
    return result


def iter_cells(rows: int, cols: int) -> Iterable[tuple[int, int]]:
    for row in range(rows):
        for col in range(cols):
            yield row, col


def cell_from_pixel(
    x: int,
    y: int,
    origin_x: int,
    origin_y: int,
    cell: int,
    rows: int,
    cols: int,
) -> tuple[int, int] | None:
    """把窗口坐标映射回棋盘行列。点在棋盘外时返回 None。"""
    if cell <= 0:
        return None
    col = (x - origin_x) // cell
    row = (y - origin_y) // cell
    if in_bounds(rows, cols, row, col):
        return row, col
    return None


class Board:
    def __init__(self, rows: int, cols: int, mine_count: int) -> None:
        if mine_count < 1 or mine_count >= rows * cols:
            raise ValueError("雷数必须小于格子总数且至少为 1")
        self.rows = rows
        self.cols = cols
        self.mine_count = mine_count
        self.mines = empty_grid(rows, cols, False)
        self.counts = empty_grid(rows, cols, 0)
        self.revealed = empty_grid(rows, cols, False)
        self.flagged = empty_grid(rows, cols, False)
        self.planted = False
        self.exploded: tuple[int, int] | None = None
        self.lost = False
        self.won = False

    def reset(self) -> None:
        self.mines = empty_grid(self.rows, self.cols, False)
        self.counts = empty_grid(self.rows, self.cols, 0)
        self.revealed = empty_grid(self.rows, self.cols, False)
        self.flagged = empty_grid(self.rows, self.cols, False)
        self.planted = False
        self.exploded = None
        self.lost = False
        self.won = False

    def remaining_flags(self) -> int:
        flagged = sum(1 for row, col in iter_cells(self.rows, self.cols) if self.flagged[row][col])
        return self.mine_count - flagged

    def revealed_safe_count(self) -> int:
        total = 0
        for row, col in iter_cells(self.rows, self.cols):
            if self.revealed[row][col] and not self.mines[row][col]:
                total += 1
        return total

    def plant_mines(
        self,
        safe_row: int,
        safe_col: int,
        sample: RngSample | None = None,
        rng: random.Random | None = None,
    ) -> None:
        if self.planted:
            return
        forbidden = {(safe_row, safe_col)}
        forbidden.update(neighbors(self.rows, self.cols, safe_row, safe_col))
        candidates = [
            (row, col)
            for row, col in iter_cells(self.rows, self.cols)
            if (row, col) not in forbidden
        ]
        if len(candidates) < self.mine_count:
            candidates = [
                (row, col)
                for row, col in iter_cells(self.rows, self.cols)
                if (row, col) != (safe_row, safe_col)
            ]
        picker = sample
        if picker is None:
            source = rng or random
            picker = source.sample
        chosen = picker(candidates, self.mine_count)
        self.mines = empty_grid(self.rows, self.cols, False)
        for row, col in chosen:
            self.mines[row][col] = True
        self._recompute_counts()
        self.planted = True

    def load_mines(self, mine_cells: Iterable[tuple[int, int]]) -> None:
        """测试或固定局面时直接写入地雷图。"""
        self.mines = empty_grid(self.rows, self.cols, False)
        count = 0
        for row, col in mine_cells:
            if not in_bounds(self.rows, self.cols, row, col):
                raise ValueError("地雷坐标越界")
            if not self.mines[row][col]:
                self.mines[row][col] = True
                count += 1
        self.mine_count = count
        self._recompute_counts()
        self.planted = True
        self.revealed = empty_grid(self.rows, self.cols, False)
        self.flagged = empty_grid(self.rows, self.cols, False)
        self.exploded = None
        self.lost = False
        self.won = False

    def toggle_flag(self, row: int, col: int) -> bool:
        if self.lost or self.won:
            return False
        if not in_bounds(self.rows, self.cols, row, col):
            return False
        if self.revealed[row][col]:
            return False
        self.flagged[row][col] = not self.flagged[row][col]
        return True

    def reveal(self, row: int, col: int) -> list[tuple[int, int]]:
        """翻开一格。返回本次新翻开的安全格列表。踩雷时进入失败。"""
        if self.lost or self.won:
            return []
        if not in_bounds(self.rows, self.cols, row, col):
            return []
        if self.revealed[row][col] or self.flagged[row][col]:
            return []
        if not self.planted:
            self.plant_mines(row, col)
        if self.mines[row][col]:
            self._explode(row, col)
            return []
        opened = self._flood_reveal(row, col)
        self._check_win()
        return opened

    def chord(self, row: int, col: int) -> list[tuple[int, int]]:
        if self.lost or self.won or not self.planted:
            return []
        if not in_bounds(self.rows, self.cols, row, col):
            return []
        if not self.revealed[row][col] or self.counts[row][col] <= 0:
            return []
        around = neighbors(self.rows, self.cols, row, col)
        flags = sum(1 for n_row, n_col in around if self.flagged[n_row][n_col])
        if flags != self.counts[row][col]:
            return []
        opened: list[tuple[int, int]] = []
        for n_row, n_col in around:
            if self.flagged[n_row][n_col] or self.revealed[n_row][n_col]:
                continue
            if self.mines[n_row][n_col]:
                self._explode(n_row, n_col)
                return opened
            opened.extend(self._flood_reveal(n_row, n_col))
            if self.lost:
                return opened
        self._check_win()
        return opened

    def _flood_reveal(self, row: int, col: int) -> list[tuple[int, int]]:
        """递归展开空白区域。数字格是递归边界。"""
        opened: list[tuple[int, int]] = []
        self._flood_reveal_into(row, col, opened)
        return opened

    def _flood_reveal_into(self, row: int, col: int, opened: list[tuple[int, int]]) -> None:
        if not in_bounds(self.rows, self.cols, row, col):
            return
        if self.revealed[row][col] or self.flagged[row][col]:
            return
        if self.mines[row][col]:
            return
        self.revealed[row][col] = True
        opened.append((row, col))
        if self.counts[row][col] != 0:
            return
        for n_row, n_col in neighbors(self.rows, self.cols, row, col):
            self._flood_reveal_into(n_row, n_col, opened)

    def _explode(self, row: int, col: int) -> None:
        self.lost = True
        self.exploded = (row, col)
        self.revealed[row][col] = True
        for m_row, m_col in iter_cells(self.rows, self.cols):
            if self.mines[m_row][m_col]:
                self.revealed[m_row][m_col] = True

    def _check_win(self) -> None:
        if self.lost or not self.planted:
            return
        for row, col in iter_cells(self.rows, self.cols):
            if not self.mines[row][col] and not self.revealed[row][col]:
                return
        self.won = True
        for row, col in iter_cells(self.rows, self.cols):
            if self.mines[row][col]:
                self.flagged[row][col] = True

    def _recompute_counts(self) -> None:
        self.counts = empty_grid(self.rows, self.cols, 0)
        for row, col in iter_cells(self.rows, self.cols):
            if self.mines[row][col]:
                self.counts[row][col] = -1
                continue
            total = 0
            for n_row, n_col in neighbors(self.rows, self.cols, row, col):
                if self.mines[n_row][n_col]:
                    total += 1
            self.counts[row][col] = total

    def visible_counts(self) -> list[list[int | None]]:
        view: list[list[int | None]] = []
        for row in range(self.rows):
            line: list[int | None] = []
            for col in range(self.cols):
                if self.revealed[row][col] and not self.mines[row][col]:
                    line.append(self.counts[row][col])
                else:
                    line.append(None)
            view.append(line)
        return view
