from random import Random

from thunder.session import GameSession
from thunder.world import Enemy


def test_toggle_auto_and_level_advance(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(2))
    session.start("1.0")
    assert session.auto is False
    session.toggle_auto()
    assert session.auto is True
    session.battle.spawned = session.battle.spec()["wave"]
    session.battle.enemies = []
    session.tick()
    assert session.battle.boss is not None
    session.battle.boss.hp = 1
    session.battle.boss.alive = False
    session.battle.cleared = True
    session.tick()
    assert session.battle.level == 2
    assert session.battle.cleared is False


def test_auto_mode_moves_toward_enemy(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(3))
    session.start("2.0")
    session.battle.spawned = 99
    session.battle.enemies = [Enemy(40, 80, 0, 0, 32, 32, 3, 99, 20, "scout")]
    before = session.battle.player.x
    session.tick()
    assert session.battle.player.x < before
