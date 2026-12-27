from fishing.aim import aim_point, direction_to, intercept_time
from fishing.world import BULLET_SPEED, CANNON, Fish, Ocean, fire, hit_fish, tick


def test_intercept_stationary_target():
    origin = (0.0, 0.0)
    target = (0.0, -90.0)
    time = intercept_time(origin, target, (0.0, 0.0), 9.0)
    assert time is not None
    assert abs(time - 10.0) < 1e-6


def test_lead_aims_ahead_of_moving_fish():
    origin = CANNON
    target = (100.0, 120.0)
    velocity = (2.0, 0.0)
    point = aim_point(origin, target, velocity, BULLET_SPEED)
    assert point is not None
    assert point[0] > target[0]


def test_shot_at_aim_point_hits_moving_fish():
    origin = CANNON
    target = (100.0, 120.0)
    velocity = (2.0, 0.0)
    point = aim_point(origin, target, velocity, BULLET_SPEED)
    assert point is not None
    ocean = Ocean()
    ocean.spawn_timer = -1000
    ocean.fish.append(Fish(target[0], target[1], velocity[0], velocity[1], 16, 10, "小黄鱼", (240, 210, 80)))
    fire(ocean, direction_to(origin, point))
    gained = 0
    for _ in range(80):
        gained = tick(ocean)
        if gained:
            break
    assert gained == 10
    assert ocean.fish == []


def test_bullet_hits_fish_and_scores():
    ocean = Ocean()
    fish = Fish(100, 100, 0, 0, 16, 10, "小黄鱼", (240, 210, 80))
    ocean.fish.append(fish)
    bullet = fire(ocean, (0.0, -1.0))
    bullet.x = 100
    bullet.y = 100
    assert hit_fish(bullet, fish)
    gained = tick(ocean)
    assert gained == 10
    assert ocean.fish == []
