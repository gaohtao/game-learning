"""一局五子棋：人机轮流与自动对弈。"""

from __future__ import annotations

from pathlib import Path

from gomoku.ai import choose_move
from gomoku.board import BLACK, EMPTY, WHITE, is_full, new_board, place, winner_at
from gomoku.storage import load_wins, save_wins


class GameSession:
    def __init__(self, record_path: Path | None = None, persist: bool = True) -> None:
        self.record_path = record_path
        self.persist = persist
        self.wins = load_wins(record_path)
        self.board = new_board()
        self.mode = "1.0"
        self.current = BLACK
        self.winner = EMPTY
        self.over = False
        self.last_move: tuple[int, int] | None = None
        self.message = "黑棋先行"

    def start(self, mode: str = "1.0") -> None:
        if mode not in ("1.0", "2.0"):
            raise ValueError(f"未知模式: {mode}")
        self.mode = mode
        self.board = new_board()
        self.current = BLACK
        self.winner = EMPTY
        self.over = False
        self.last_move = None
        self.message = "黑棋先行"

    def play(self, row: int, col: int) -> bool:
        if self.over or self.current != BLACK or self.mode != "1.0":
            if self.mode == "1.0":
                return False
        if self.over:
            return False
        if not place(self.board, row, col, self.current):
            return False
        self.last_move = (row, col)
        self._after_move(row, col)
        return True

    def computer_move(self) -> tuple[int, int] | None:
        if self.over:
            return None
        row, col = choose_move(self.board, self.current)
        place(self.board, row, col, self.current)
        self.last_move = (row, col)
        self._after_move(row, col)
        return (row, col)

    def _after_move(self, row: int, col: int) -> None:
        won = winner_at(self.board, row, col)
        if won:
            self.winner = won
            self.over = True
            if won == BLACK:
                self.wins += 1
                if self.persist:
                    save_wins(self.wins, self.record_path)
                self.message = "黑棋获胜"
            else:
                self.message = "白棋获胜"
            return
        if is_full(self.board):
            self.over = True
            self.message = "和棋"
            return
        self.current = WHITE if self.current == BLACK else BLACK
        self.message = "轮到黑棋" if self.current == BLACK else "轮到白棋"
