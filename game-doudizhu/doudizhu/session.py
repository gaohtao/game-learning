"""斗地主状态机：发牌、叫分、轮转出牌。"""

from __future__ import annotations

from pathlib import Path
from random import Random

from doudizhu.ai import choose_bid, choose_play
from doudizhu.cards import Card, deal, remove_cards
from doudizhu.patterns import Combo, beats, parse_combo
from doudizhu.storage import load_wins, save_wins

BIDDING = "BIDDING"
PLAYING = "PLAYING"
OVER = "OVER"


class GameSession:
    def __init__(
        self,
        record_path: Path | None = None,
        persist: bool = True,
        rng: Random | None = None,
    ) -> None:
        self.record_path = record_path
        self.persist = persist
        self.wins = load_wins(record_path)
        self.rng = rng or Random()
        self.mode = "1.0"
        self.phase = BIDDING
        self.hands: list[list[Card]] = [[], [], []]
        self.bottom: list[Card] = []
        self.current = 0
        self.bids = [0, 0, 0]
        self.bid_count = 0
        self.highest_bid = 0
        self.landlord: int | None = None
        self.last_combo: Combo | None = None
        self.last_player: int | None = None
        self.pass_count = 0
        self.winner: int | None = None
        self.message = ""
        self.start("1.0")

    def start(self, mode: str = "1.0") -> None:
        if mode not in ("1.0", "2.0"):
            raise ValueError(f"未知模式: {mode}")
        self.mode = mode
        self._deal()

    def _deal(self) -> None:
        self.hands, self.bottom = deal(self.rng)
        self.phase = BIDDING
        self.current = 0
        self.bids = [0, 0, 0]
        self.bid_count = 0
        self.highest_bid = 0
        self.landlord = None
        self.last_combo = None
        self.last_player = None
        self.pass_count = 0
        self.winner = None
        self.message = "请叫分"

    def bid(self, score: int) -> bool:
        if self.phase != BIDDING:
            return False
        if score not in (0, 1, 2, 3) or (score != 0 and score <= self.highest_bid):
            return False
        self.bids[self.current] = score
        if score > self.highest_bid:
            self.highest_bid = score
            self.landlord = self.current
        self.bid_count += 1
        if self.highest_bid == 3 or self.bid_count == 3:
            self._finish_bidding()
        else:
            self.current = (self.current + 1) % 3
            self.message = f"玩家{self.current + 1}叫分"
        return True

    def play(self, cards: list[Card]) -> bool:
        if self.phase != PLAYING:
            return False
        combo = parse_combo(cards)
        if combo is None or not beats(combo, self.last_combo):
            self.message = "牌型不合法或压不住"
            return False
        try:
            self.hands[self.current] = remove_cards(self.hands[self.current], cards)
        except ValueError:
            return False
        self.last_combo = combo
        self.last_player = self.current
        self.pass_count = 0
        self.message = f"玩家{self.current + 1}打出{combo.name()}"
        if not self.hands[self.current]:
            self._finish_game(self.current)
            return True
        self.current = (self.current + 1) % 3
        return True

    def pass_turn(self) -> bool:
        if self.phase != PLAYING or self.last_combo is None or self.last_player == self.current:
            self.message = "现在必须出牌"
            return False
        self.pass_count += 1
        self.message = f"玩家{self.current + 1}不要"
        if self.pass_count >= 2:
            self.current = self.last_player if self.last_player is not None else self.current
            self.last_combo = None
            self.pass_count = 0
            self.message = f"玩家{self.current + 1}继续出牌"
        else:
            self.current = (self.current + 1) % 3
        return True

    def tick_ai(self) -> None:
        if self.phase == OVER:
            return
        if self.mode == "1.0" and self.current == 0:
            return
        if self.phase == BIDDING:
            score = choose_bid(self.hands[self.current], self.highest_bid)
            self.bid(score)
            return
        if self.phase == PLAYING:
            combo = choose_play(
                self.hands[self.current],
                self.last_combo,
                self.current == self.landlord,
                None if self.last_player is None else self.last_player == self.landlord,
            )
            if combo is None:
                if not self.pass_turn() and self.last_combo is None:
                    lead = choose_play(self.hands[self.current], None, self.current == self.landlord, None)
                    if lead:
                        self.play(list(lead.cards))
            else:
                self.play(list(combo.cards))

    def _finish_bidding(self) -> None:
        if self.landlord is None or self.highest_bid == 0:
            self.message = "无人叫分，重新发牌"
            self._deal()
            return
        self.hands[self.landlord] = sorted(self.hands[self.landlord] + self.bottom)
        self.phase = PLAYING
        self.current = self.landlord
        self.last_combo = None
        self.message = f"玩家{self.landlord + 1}成为地主"

    def _finish_game(self, winner: int) -> None:
        self.phase = OVER
        self.winner = winner
        landlord_win = winner == self.landlord
        player_win = (self.landlord == 0 and landlord_win) or (self.landlord != 0 and not landlord_win)
        if player_win:
            self.wins += 1
            if self.persist:
                save_wins(self.wins, self.record_path)
        role = "地主" if landlord_win else "农民"
        self.message = f"{role}获胜"
