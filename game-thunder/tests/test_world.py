from random import Random

from thunder.weapons import player_shot_specs
from thunder.world import (
    Bullet,
    Enemy,
    Item,
    apply_item,
    fire_player,
    new_battle,
    tick,
    use_bomb,
)


def test_scroll_advances_each_tick():
    battle = new_battle(1, Random(1))
    before = battle.scroll
    tick(battle)
    assert battle.scroll > before


def test_weapon_levels_change_shot_count():
    assert len(player_shot_specs(100, 200, 1)) == 1
    assert len(player_shot_specs(100, 200, 2)) == 2
    assert len(player_shot_specs(100, 200, 3)) == 3
    assert len(player_shot_specs(100, 200, 4)) == 5


def test_p_and_b_items_upgrade_player():
    battle = new_battle(1, Random(1))
    apply_item(battle, "P")
    apply_item(battle, "B")
    assert battle.player.weapon == 2
    assert battle.player.bombs == 2


def test_player_bullet_destroys_enemy():
    battle = new_battle(1, Random(1))
    battle.spawned = 99
    battle.enemies.append(Enemy(200, 200, 0, 0, 32, 32, 1, 99, 20, "scout"))
    battle.bullets.append(Bullet(210, 210, 0, 0, 6, 12, 1, True))
    tick(battle)
    assert battle.enemies == []
    assert battle.score >= 20


def test_bomb_clears_enemy_shots_and_hurts_boss():
    battle = new_battle(1, Random(1))
    battle.spawned = battle.spec()["wave"]
    tick(battle)
    assert battle.boss is not None
    hp = battle.boss.hp
    battle.bullets.append(Bullet(40, 40, 0, 3, 6, 10, 1, False))
    assert use_bomb(battle)
    assert battle.boss.hp == hp - 18
    assert all(bullet.friendly or not bullet.alive for bullet in battle.bullets)


def test_pickup_item_by_overlap():
    battle = new_battle(1, Random(1))
    battle.spawned = 99
    player = battle.player
    battle.items.append(Item(player.x, player.y, "P"))
    tick(battle)
    assert player.weapon == 2
