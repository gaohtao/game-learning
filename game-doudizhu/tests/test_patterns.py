from doudizhu.cards import Card, deal, full_deck
from doudizhu.patterns import all_combos, beats, parse_combo


def C(rank, suit=0):
    return Card(rank, suit)


def test_deck_has_54_cards():
    deck = full_deck()
    assert len(deck) == 54
    hands, bottom = deal()
    assert [len(hand) for hand in hands] == [17, 17, 17]
    assert len(bottom) == 3


def test_parse_basic_patterns():
    assert parse_combo([C(5)]).kind == "single"
    assert parse_combo([C(8, 0), C(8, 1)]).kind == "pair"
    assert parse_combo([C(9, 0), C(9, 1), C(9, 2)]).kind == "triple"
    assert parse_combo([C(9, 0), C(9, 1), C(9, 2), C(4)]).kind == "triple_one"
    assert parse_combo([C(3), C(4), C(5), C(6), C(7)]).kind == "straight"
    assert parse_combo([C(7, 0), C(7, 1), C(7, 2), C(7, 3)]).kind == "bomb"
    assert parse_combo([C(16), C(17, 1)]).kind == "rocket"


def test_straight_cannot_include_two():
    assert parse_combo([C(11), C(12), C(13), C(14), C(15)]) is None


def test_bomb_beats_pair_and_rocket_beats_bomb():
    pair = parse_combo([C(9, 0), C(9, 1)])
    bomb = parse_combo([C(4, 0), C(4, 1), C(4, 2), C(4, 3)])
    rocket = parse_combo([C(16), C(17, 1)])
    assert beats(bomb, pair)
    assert beats(rocket, bomb)
    assert not beats(pair, bomb)


def test_all_combos_finds_pair_and_straight():
    hand = [C(3), C(4), C(5), C(6), C(7), C(9, 0), C(9, 1)]
    kinds = {combo.kind for combo in all_combos(hand)}
    assert "straight" in kinds
    assert "pair" in kinds
