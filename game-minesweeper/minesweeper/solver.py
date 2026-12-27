"""根据可见数字和旗帜推理下一步。不读取未揭晓的地雷图。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from minesweeper.board import iter_cells, neighbors


@dataclass(frozen=True)
class Action:
    kind: str
    row: int
    col: int
    reason: str

    def label(self) -> str:
        verb = "翻开" if self.kind == "reveal" else "标记"
        return f"下一步：{verb} 第{self.row + 1}行第{self.col + 1}列"


def choose_action(view: dict[str, Any]) -> Action | None:
    if view.get("won") or view.get("lost"):
        return None
    rows = int(view["rows"])
    cols = int(view["cols"])
    if not view.get("started"):
        return Action("reveal", rows // 2, cols // 2, "开局先翻开中心格")

    revealed = view["revealed"]
    flagged = view["flagged"]
    counts = view["counts"]
    mine_count = int(view["mine_count"])

    hidden = [
        (row, col)
        for row, col in iter_cells(rows, cols)
        if not revealed[row][col] and not flagged[row][col]
    ]
    if not hidden:
        return None

    certain_mines, certain_safes = _basic_constraints(rows, cols, revealed, flagged, counts)
    certain_mines, certain_safes = _subset_constraints(
        rows, cols, revealed, flagged, counts, certain_mines, certain_safes
    )
    certain_mines, certain_safes = _global_constraints(
        hidden, flagged, mine_count, certain_mines, certain_safes
    )

    for row, col in sorted(certain_mines):
        if not revealed[row][col] and not flagged[row][col]:
            return Action("flag", row, col, "周围数字已能判定这里是雷")
    for row, col in sorted(certain_safes):
        if not revealed[row][col] and not flagged[row][col]:
            return Action("reveal", row, col, "周围数字已能判定这里安全")

    row, col = _safest_hidden(rows, cols, hidden, revealed, flagged, counts, mine_count)
    return Action("reveal", row, col, "没有必然步，选择当前估计最安全的格子")


def _hidden_neighbors(
    rows: int,
    cols: int,
    revealed: list[list[bool]],
    flagged: list[list[bool]],
    row: int,
    col: int,
) -> list[tuple[int, int]]:
    result = []
    for n_row, n_col in neighbors(rows, cols, row, col):
        if not revealed[n_row][n_col] and not flagged[n_row][n_col]:
            result.append((n_row, n_col))
    return result


def _flag_neighbors(
    rows: int,
    cols: int,
    flagged: list[list[bool]],
    row: int,
    col: int,
) -> int:
    return sum(1 for n_row, n_col in neighbors(rows, cols, row, col) if flagged[n_row][n_col])


def _basic_constraints(
    rows: int,
    cols: int,
    revealed: list[list[bool]],
    flagged: list[list[bool]],
    counts: list[list[int | None]],
) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    mines: set[tuple[int, int]] = set()
    safes: set[tuple[int, int]] = set()
    for row, col in iter_cells(rows, cols):
        value = counts[row][col]
        if not revealed[row][col] or value is None or value <= 0:
            continue
        hidden = _hidden_neighbors(rows, cols, revealed, flagged, row, col)
        remain = value - _flag_neighbors(rows, cols, flagged, row, col)
        if not hidden:
            continue
        if remain == 0:
            safes.update(hidden)
        elif remain == len(hidden):
            mines.update(hidden)
    return mines, safes


def _constraint_list(
    rows: int,
    cols: int,
    revealed: list[list[bool]],
    flagged: list[list[bool]],
    counts: list[list[int | None]],
) -> list[tuple[frozenset[tuple[int, int]], int]]:
    items: list[tuple[frozenset[tuple[int, int]], int]] = []
    for row, col in iter_cells(rows, cols):
        value = counts[row][col]
        if not revealed[row][col] or value is None or value <= 0:
            continue
        hidden = _hidden_neighbors(rows, cols, revealed, flagged, row, col)
        remain = value - _flag_neighbors(rows, cols, flagged, row, col)
        if hidden and remain >= 0:
            items.append((frozenset(hidden), remain))
    return items


def _subset_constraints(
    rows: int,
    cols: int,
    revealed: list[list[bool]],
    flagged: list[list[bool]],
    counts: list[list[int | None]],
    mines: set[tuple[int, int]],
    safes: set[tuple[int, int]],
) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    constraints = _constraint_list(rows, cols, revealed, flagged, counts)
    changed = True
    guard = 0
    while changed and guard < 32:
        guard += 1
        changed = False
        for left_cells, left_mines in constraints:
            for right_cells, right_mines in constraints:
                if not (left_cells < right_cells):
                    continue
                extra = right_cells - left_cells
                extra_mines = right_mines - left_mines
                if extra_mines == 0:
                    new_safes = extra - safes
                    if new_safes:
                        safes.update(new_safes)
                        changed = True
                elif extra_mines == len(extra):
                    new_mines = extra - mines
                    if new_mines:
                        mines.update(new_mines)
                        changed = True
        if changed:
            # 已判定的格子从后续约束里拿掉，相当于先在脑中标旗或翻开。
            reduced: list[tuple[frozenset[tuple[int, int]], int]] = []
            for cells, remain in constraints:
                known_mines = len(cells & mines)
                leftover = frozenset(cell for cell in cells if cell not in mines and cell not in safes)
                new_remain = remain - known_mines
                if leftover and new_remain >= 0:
                    reduced.append((leftover, new_remain))
                    if new_remain == 0:
                        safes.update(leftover)
                    elif new_remain == len(leftover):
                        mines.update(leftover)
            constraints = reduced
    return mines, safes


def _global_constraints(
    hidden: list[tuple[int, int]],
    flagged: list[list[bool]],
    mine_count: int,
    mines: set[tuple[int, int]],
    safes: set[tuple[int, int]],
) -> tuple[set[tuple[int, int]], set[tuple[int, int]]]:
    flagged_count = sum(1 for row in flagged for value in row if value)
    known_unflagged_mines = [cell for cell in hidden if cell in mines]
    unknown = [cell for cell in hidden if cell not in mines and cell not in safes]
    remain_mines = mine_count - flagged_count - len(known_unflagged_mines)
    if remain_mines <= 0:
        safes.update(unknown)
    elif remain_mines == len(unknown):
        mines.update(unknown)
    return mines, safes


def _safest_hidden(
    rows: int,
    cols: int,
    hidden: list[tuple[int, int]],
    revealed: list[list[bool]],
    flagged: list[list[bool]],
    counts: list[list[int | None]],
    mine_count: int,
) -> tuple[int, int]:
    flagged_count = sum(1 for row in flagged for value in row if value)
    remain_mines = max(0, mine_count - flagged_count)
    global_risk = remain_mines / max(1, len(hidden))

    def risk(cell: tuple[int, int]) -> tuple[float, int, int, int]:
        row, col = cell
        local: list[float] = []
        frontier = 0
        for n_row, n_col in neighbors(rows, cols, row, col):
            value = counts[n_row][n_col]
            if revealed[n_row][n_col] and value:
                frontier = 1
                around = _hidden_neighbors(rows, cols, revealed, flagged, n_row, n_col)
                remain = value - _flag_neighbors(rows, cols, flagged, n_row, n_col)
                if around:
                    local.append(remain / len(around))
        estimate = max(local) if local else global_risk
        # 风险低优先；同样风险时优先边界格，再按行列稳定排序。
        return (estimate, 0 if frontier else 1, row, col)

    return min(hidden, key=risk)
