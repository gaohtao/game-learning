"""五个关卡的出怪、滚动和 Boss 参数。"""

from __future__ import annotations

LEVEL_COUNT = 5

LEVELS = (
    {
        "name": "近地巡逻",
        "scroll": 1.2,
        "wave": 8,
        "enemy_hp": 2,
        "enemy_speed": 1.6,
        "enemy_fire": 70,
        "boss_hp": 40,
        "boss_name": "巡逻旗舰",
    },
    {
        "name": "云层交火",
        "scroll": 1.5,
        "wave": 10,
        "enemy_hp": 3,
        "enemy_speed": 1.9,
        "enemy_fire": 60,
        "boss_hp": 55,
        "boss_name": "风暴炮艇",
    },
    {
        "name": "峡谷突防",
        "scroll": 1.8,
        "wave": 12,
        "enemy_hp": 3,
        "enemy_speed": 2.2,
        "enemy_fire": 52,
        "boss_hp": 70,
        "boss_name": "峡谷守卫",
    },
    {
        "name": "夜航封锁",
        "scroll": 2.1,
        "wave": 14,
        "enemy_hp": 4,
        "enemy_speed": 2.4,
        "enemy_fire": 46,
        "boss_hp": 90,
        "boss_name": "夜航母舰",
    },
    {
        "name": "雷霆核心",
        "scroll": 2.4,
        "wave": 16,
        "enemy_hp": 5,
        "enemy_speed": 2.7,
        "enemy_fire": 40,
        "boss_hp": 120,
        "boss_name": "雷霆核心",
    },
)


def level_spec(index: int) -> dict:
    if index < 1 or index > LEVEL_COUNT:
        raise ValueError(f"无关卡: {index}")
    return LEVELS[index - 1]
