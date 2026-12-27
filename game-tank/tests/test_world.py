from tank.levels import LEVEL_COUNT, parse_level
from tank.pathfinding import astar
from tank.world import BRICK, STEEL, fire, try_move, update_bullets, walkable


def test_ten_levels_parse_and_are_connected():
    assert LEVEL_COUNT == 10
    for index in range(1, 11):
        world = parse_level(index)
        start = world.player.tile()
        assert walkable(world, start[0], start[1])
        for spawn in world.spawn_points:
            assert astar(world, start, spawn) is not None


def test_tank_cannot_enter_steel():
    world = parse_level(1)
    world.player.x = 2
    world.player.y = 2
    assert try_move(world, world.player, "left") is False


def test_bullet_destroys_brick_and_stops():
    world = parse_level(1)
    world.tiles[1][3] = BRICK
    world.player.x = 2 * 32 + 2
    world.player.y = 1 * 32 + 2
    world.player.direction = "right"
    fire(world, world.player)
    for _ in range(20):
        update_bullets(world)
        if not world.bullets:
            break
    assert world.tiles[1][3] != BRICK
    assert world.bullets == []


def test_bullet_stops_on_steel():
    world = parse_level(1)
    world.tiles[1][3] = STEEL
    world.player.x = 2 * 32 + 2
    world.player.y = 1 * 32 + 2
    world.player.direction = "right"
    fire(world, world.player)
    for _ in range(20):
        update_bullets(world)
        if not world.bullets:
            break
    assert world.tiles[1][3] == STEEL
    assert world.bullets == []


def test_astar_goes_around_wall():
    world = parse_level(1)
    path = astar(world, (1, 1), (1, 9))
    assert path is not None
    assert path[0] == (1, 1)
    assert path[-1] == (1, 9)
    assert len(path) >= 9
