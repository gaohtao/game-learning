"""五子棋搜索：候选点、局面估价和浅层预判。"""

from __future__ import annotations

from gomoku.board import BLACK, DIRS, EMPTY, SIZE, WHITE, in_bounds, winner_at

SCORE = {
    5: 100000,
    4: 8000,
    3: 600,
    2: 40,
    1: 2,
}


def choose_move(board: list[list[int]], stone: int, depth: int = 2) -> tuple[int, int]:
    opponent = WHITE if stone == BLACK else BLACK
    win = _find_winning_move(board, stone)
    if win:
        return win
    block = _find_winning_move(board, opponent)
    if block:
        return block
    best_move = (SIZE // 2, SIZE // 2)
    best_score = -10**9
    for row, col in candidates(board):
        board[row][col] = stone
        score = _minimax(board, depth - 1, False, stone, opponent, -10**9, 10**9)
        board[row][col] = EMPTY
        if score > best_score:
            best_score = score
            best_move = (row, col)
    return best_move


def candidates(board: list[list[int]]) -> list[tuple[int, int]]:
    occupied = [(r, c) for r in range(SIZE) for c in range(SIZE) if board[r][c] != EMPTY]
    if not occupied:
        return [(SIZE // 2, SIZE // 2)]
    found: set[tuple[int, int]] = set()
    for row, col in occupied:
        for dr in range(-2, 3):
            for dc in range(-2, 3):
                nr, nc = row + dr, col + dc
                if in_bounds(nr, nc) and board[nr][nc] == EMPTY:
                    found.add((nr, nc))
    return sorted(found)


def evaluate(board: list[list[int]], stone: int) -> int:
    opponent = WHITE if stone == BLACK else BLACK
    return _score_side(board, stone) - _score_side(board, opponent)


def _minimax(
    board: list[list[int]],
    depth: int,
    maximizing: bool,
    stone: int,
    opponent: int,
    alpha: int,
    beta: int,
) -> int:
    if depth == 0:
        return evaluate(board, stone)
    moves = candidates(board)
    if maximizing:
        value = -10**9
        for row, col in moves:
            board[row][col] = stone
            if winner_at(board, row, col) == stone:
                board[row][col] = EMPTY
                return 100000
            value = max(value, _minimax(board, depth - 1, False, stone, opponent, alpha, beta))
            board[row][col] = EMPTY
            alpha = max(alpha, value)
            if beta <= alpha:
                break
        return value
    value = 10**9
    for row, col in moves:
        board[row][col] = opponent
        if winner_at(board, row, col) == opponent:
            board[row][col] = EMPTY
            return -100000
        value = min(value, _minimax(board, depth - 1, True, stone, opponent, alpha, beta))
        board[row][col] = EMPTY
        beta = min(beta, value)
        if beta <= alpha:
            break
    return value


def _find_winning_move(board: list[list[int]], stone: int) -> tuple[int, int] | None:
    for row, col in candidates(board):
        board[row][col] = stone
        won = winner_at(board, row, col) == stone
        board[row][col] = EMPTY
        if won:
            return (row, col)
    return None


def _score_side(board: list[list[int]], stone: int) -> int:
    total = 0
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col] != stone:
                continue
            for dr, dc in DIRS:
                prev_r, prev_c = row - dr, col - dc
                if in_bounds(prev_r, prev_c) and board[prev_r][prev_c] == stone:
                    continue
                length, open_ends = _line(board, row, col, dr, dc, stone)
                if length >= 5:
                    total += SCORE[5]
                else:
                    total += SCORE.get(length, 0) * (2 if open_ends == 2 else 1)
    return total


def _line(board: list[list[int]], row: int, col: int, dr: int, dc: int, stone: int) -> tuple[int, int]:
    length = 0
    r, c = row, col
    while in_bounds(r, c) and board[r][c] == stone:
        length += 1
        r += dr
        c += dc
    open_ends = 0
    if in_bounds(r, c) and board[r][c] == EMPTY:
        open_ends += 1
    prev_r, prev_c = row - dr, col - dc
    if in_bounds(prev_r, prev_c) and board[prev_r][prev_c] == EMPTY:
        open_ends += 1
    return length, open_ends
