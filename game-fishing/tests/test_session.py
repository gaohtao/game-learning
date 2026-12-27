from random import Random

from fishing.session import GameSession
from fishing.world import Fish


def test_manual_shot_and_auto_mode(score_path):
    session = GameSession(score_path=score_path, persist=False, rng=Random(1))
    session.start("1.0")
    assert session.ocean.fish
    assert session.shoot_at((200, 80))
    session.start("2.0")
    session.ocean.fish = [Fish(200, 120, 1.5, 0, 18, 20, "热带鱼", (80, 200, 220))]
    session.tick()
    assert session.last_aim is not None
    assert session.ocean.bullets or session.cooldown > 0
