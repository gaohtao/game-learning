"""叫分、跟牌、拆牌的价值分析。"""

from __future__ import annotations

from collections import Counter

from doudizhu.cards import Card, ranks_of
from doudizhu.patterns import Combo, all_combos, beats


def hand_value(hand: list[Card]) -> int:
    counts = Counter(ranks_of(hand))
    value = 0
    value += counts[15] * 2
    value += counts[16] * 3
    value += counts[17] * 4
    value += sum(6 for rank, count in counts.items() if count == 4)
    if counts[16] and counts[17]:
        value += 4
    value += _longest_straight(counts)
    value -= max(0, _split_count(hand) - 6)
    return value


def choose_bid(hand: list[Card], current: int) -> int:
    value = hand_value(hand)
    want = 0
    if value >= 10:
        want = 1
    if value >= 14:
        want = 2
    if value >= 18:
        want = 3
    return want if want > current else 0


def choose_play(
    hand: list[Card],
    current: Combo | None,
    landlord: bool,
    last_player_landlord: bool | None,
) -> Combo | None:
    combos = all_combos(hand)
    finishing = [combo for combo in combos if len(combo.cards) == len(hand) and beats(combo, current)]
    if finishing:
        return min(finishing, key=lambda combo: (combo.kind == "bomb", combo.rank, len(combo.cards)))

    if current is None:
        return _lead(combos)

    if last_player_landlord is False and not landlord:
        return None

    candidates = [combo for combo in combos if beats(combo, current)]
    if not candidates:
        return None
    non_bombs = [combo for combo in candidates if combo.kind not in ("bomb", "rocket")]
    pool = non_bombs or candidates
    return min(pool, key=lambda combo: (combo.kind != current.kind, combo.rank, len(combo.cards)))


def _lead(combos: list[Combo]) -> Combo:
    useful = [combo for combo in combos if combo.kind not in ("bomb", "rocket")]
    pool = useful or combos
    return min(
        pool,
        key=lambda combo: (
            0 if combo.kind in ("straight", "pairs", "triple_two", "triple_one", "triple") else 1,
            combo.rank,
            -len(combo.cards),
        ),
    )


def _longest_straight(counts: Counter[int]) -> int:
    best = 0
    run = 0
    for rank in range(3, 15):
        if counts[rank]:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best if best >= 5 else 0


def _split_count(hand: list[Card]) -> int:
    remain = list(hand)
    steps = 0
    while remain:
        combos = all_combos(remain)
        if not combos:
            break
        choice = _lead(combos)
        for card in choice.cards:
            remain.remove(card)
        steps += 1
        if steps > 20:
            break
    return steps
