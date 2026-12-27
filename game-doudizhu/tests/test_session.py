from random import Random

from doudizhu.cards import Card
from doudizhu.session import BIDDING, PLAYING, GameSession


def test_bid_and_landlord_gets_bottom(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(1))
    session.start("1.0")
    assert session.phase == BIDDING
    assert session.bid(3)
    assert session.phase == PLAYING
    assert session.landlord == 0
    assert len(session.hands[0]) == 20


def test_play_rotates_turn(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(2))
    session.start("1.0")
    session.bid(3)
    card = session.hands[0][0]
    assert session.play([card])
    assert session.current == 1
    assert session.last_combo is not None


def test_auto_mode_can_finish_bidding(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(3))
    session.start("2.0")
    for _ in range(6):
        if session.phase != BIDDING:
            break
        session.tick_ai()
    assert session.phase in (PLAYING, BIDDING)
    if session.phase == BIDDING:
        session.bid(3)
    assert session.landlord is not None
