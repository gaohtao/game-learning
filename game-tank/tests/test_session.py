from random import Random

from tank.session import GameSession


def test_start_spawns_enemies(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(1))
    session.start(1, "1.0")
    assert session.world.player.alive
    assert session.world.enemies
    assert session.lives == 3


def test_manual_move_and_shoot(record_path):
    session = GameSession(record_path=record_path, persist=False, rng=Random(2))
    session.start(1, "1.0")
    x = session.world.player.x
    session.tick("right", False)
    assert session.world.player.x >= x
    session.tick(None, True)
    assert session.world.bullets or session.world.player.cooldown > 0


def test_auto_modes_tick_without_crash(record_path):
    for mode in ("2.0", "3.0"):
        session = GameSession(record_path=record_path, persist=False, rng=Random(3))
        session.start(1, mode)
        for _ in range(30):
            session.tick()
        assert session.world.player.alive or session.lives < 3 or session.lost
