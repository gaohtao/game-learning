"""牌型扫描与比较。"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from doudizhu.cards import Card, ranks_of

KIND_NAMES = {
    "single": "单张",
    "pair": "对子",
    "triple": "三张",
    "triple_one": "三带一",
    "triple_two": "三带二",
    "straight": "顺子",
    "pairs": "连对",
    "bomb": "炸弹",
    "rocket": "王炸",
}


@dataclass(frozen=True)
class Combo:
    kind: str
    rank: int
    length: int
    cards: tuple[Card, ...]

    def name(self) -> str:
        return KIND_NAMES[self.kind]


def parse_combo(cards: list[Card] | tuple[Card, ...]) -> Combo | None:
    cards = tuple(sorted(cards))
    n = len(cards)
    if n == 0:
        return None
    counts = Counter(ranks_of(cards))
    ranks = sorted(counts)
    values = sorted(counts.values(), reverse=True)

    if n == 2 and set(ranks) == {16, 17}:
        return Combo("rocket", 17, 1, cards)
    if n == 4 and values == [4]:
        return Combo("bomb", ranks[0], 1, cards)
    if n == 1:
        return Combo("single", ranks[0], 1, cards)
    if n == 2 and values == [2]:
        return Combo("pair", ranks[0], 1, cards)
    if n == 3 and values == [3]:
        return Combo("triple", ranks[0], 1, cards)
    if n == 4 and values == [3, 1]:
        triple = next(rank for rank, count in counts.items() if count == 3)
        return Combo("triple_one", triple, 1, cards)
    if n == 5 and values == [3, 2]:
        triple = next(rank for rank, count in counts.items() if count == 3)
        return Combo("triple_two", triple, 1, cards)
    if n >= 5 and values == [1] * n and _is_consecutive(ranks) and ranks[-1] <= 14:
        return Combo("straight", ranks[-1], n, cards)
    if n >= 6 and n % 2 == 0 and values == [2] * (n // 2) and _is_consecutive(ranks) and ranks[-1] <= 14:
        return Combo("pairs", ranks[-1], n // 2, cards)
    return None


def beats(challenger: Combo, current: Combo | None) -> bool:
    if current is None:
        return True
    if challenger.kind == "rocket":
        return True
    if current.kind == "rocket":
        return False
    if challenger.kind == "bomb" and current.kind != "bomb":
        return True
    if challenger.kind != current.kind or challenger.length != current.length:
        return False
    return challenger.rank > current.rank


def all_combos(hand: list[Card]) -> list[Combo]:
    cards = sorted(hand)
    by_rank: dict[int, list[Card]] = {}
    for card in cards:
        by_rank.setdefault(card.rank, []).append(card)
    result: list[Combo] = []

    if 16 in by_rank and 17 in by_rank:
        result.append(parse_combo([by_rank[16][0], by_rank[17][0]]))  # type: ignore[arg-type]

    for rank, group in by_rank.items():
        result.append(Combo("single", rank, 1, (group[0],)))
        if len(group) >= 2:
            result.append(Combo("pair", rank, 1, tuple(group[:2])))
        if len(group) >= 3:
            result.append(Combo("triple", rank, 1, tuple(group[:3])))
        if len(group) == 4:
            result.append(Combo("bomb", rank, 1, tuple(group)))

    triples = [rank for rank, group in by_rank.items() if len(group) >= 3]
    singles = [rank for rank, group in by_rank.items() if len(group) >= 1]
    pairs = [rank for rank, group in by_rank.items() if len(group) >= 2]
    for triple in triples:
        for single in singles:
            if single != triple:
                chosen = tuple(by_rank[triple][:3] + [by_rank[single][0]])
                combo = parse_combo(chosen)
                if combo:
                    result.append(combo)
        for pair in pairs:
            if pair != triple:
                chosen = tuple(by_rank[triple][:3] + by_rank[pair][:2])
                combo = parse_combo(chosen)
                if combo:
                    result.append(combo)

    result.extend(_straights(by_rank, 1, 5, "straight"))
    result.extend(_straights(by_rank, 2, 3, "pairs"))
    unique: dict[tuple[str, int, int, tuple[Card, ...]], Combo] = {}
    for combo in result:
        if combo is not None:
            unique[(combo.kind, combo.rank, combo.length, combo.cards)] = combo
    return list(unique.values())


def _straights(by_rank: dict[int, list[Card]], need: int, min_len: int, kind: str) -> list[Combo]:
    usable = [rank for rank in range(3, 15) if len(by_rank.get(rank, [])) >= need]
    result: list[Combo] = []
    start = 0
    while start < len(usable):
        end = start
        while end + 1 < len(usable) and usable[end + 1] == usable[end] + 1:
            end += 1
        run = usable[start : end + 1]
        for length in range(min_len, len(run) + 1):
            for offset in range(0, len(run) - length + 1):
                ranks = run[offset : offset + length]
                cards: list[Card] = []
                for rank in ranks:
                    cards.extend(by_rank[rank][:need])
                combo = parse_combo(cards)
                if combo and combo.kind == kind:
                    result.append(combo)
        start = end + 1
    return result


def _is_consecutive(ranks: list[int]) -> bool:
    return all(ranks[i] + 1 == ranks[i + 1] for i in range(len(ranks) - 1))
