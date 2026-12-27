"""一副 54 张牌：点数、花色和发牌。"""

from __future__ import annotations

from dataclasses import dataclass
from random import Random

SUITS = ("♠", "♥", "♣", "♦")
RANK_NAMES = {
    3: "3",
    4: "4",
    5: "5",
    6: "6",
    7: "7",
    8: "8",
    9: "9",
    10: "10",
    11: "J",
    12: "Q",
    13: "K",
    14: "A",
    15: "2",
    16: "小王",
    17: "大王",
}


@dataclass(frozen=True, order=True)
class Card:
    rank: int
    suit: int

    def label(self) -> str:
        if self.rank >= 16:
            return RANK_NAMES[self.rank]
        return f"{SUITS[self.suit]}{RANK_NAMES[self.rank]}"

    def red(self) -> bool:
        return self.suit in (1, 3) or self.rank == 17


def full_deck() -> list[Card]:
    cards = [Card(rank, suit) for rank in range(3, 16) for suit in range(4)]
    cards.append(Card(16, 0))
    cards.append(Card(17, 1))
    return cards


def deal(rng: Random | None = None) -> tuple[list[list[Card]], list[Card]]:
    rng = rng or Random()
    deck = full_deck()
    rng.shuffle(deck)
    hands = [sorted(deck[0:17]), sorted(deck[17:34]), sorted(deck[34:51])]
    bottom = sorted(deck[51:])
    return hands, bottom


def ranks_of(cards: list[Card] | tuple[Card, ...]) -> list[int]:
    return [card.rank for card in cards]


def remove_cards(hand: list[Card], cards: list[Card] | tuple[Card, ...]) -> list[Card]:
    remain = list(hand)
    for card in cards:
        remain.remove(card)
    return remain
