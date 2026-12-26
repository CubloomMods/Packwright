"""What Mineshoku's code adds to a creature's drops, beyond its loot table (`ForgingEvents.onDrops` in the pinned mod, read from the jar).

By the rank the creature rolled (between its kind's min and max rank, see data/mob_ranks.json):
  S, A  one high magic stone, always
  C, B  one greater magic stone, always
  D     nothing
  E, F  one lesser magic stone, half of the time
A dragon (shape DRAGON) also drops 1 to 3 dragon bones and dragon scales of its kind. The scale count depends on a table in the mod that is not
read here: SCALES_PER_KILL is an input, marked assumed, to be replaced by a measurement. Vanilla hostile mobs drop a lesser stone 5% of the time.
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.shared.emc_values import EmcValues

RANK_ORDER = ('F', 'E', 'D', 'C', 'B', 'A', 'S')

HIGH, GREATER, LESSER = ('mushoku_tensei:%s_magic_stone' % name for name in ('high', 'greater', 'lesser'))
DRAGON_BONE = 'mushoku_tensei:dragon_bone'
BONES_PER_KILL = 2.0  # 1 + nextInt(3)
VANILLA_LESSER_STONE_CHANCE = 0.05
# [assumed] Expected dragon scales per dragon kill, by the rank rolled. The mod's table (DragonScale.dropCount) gives 0 to 14 by stage.
SCALES_PER_KILL = {'C': 1.0, 'B': 1.0, 'A': 3.0, 'S': 6.0}

# What Mineshoku adds in code, as items: the stones, dragon bones and every dragon scale.
CODE_DROP_ITEMS = (
    LESSER,
    GREATER,
    HIGH,
    DRAGON_BONE,
    'mushoku_tensei:dragon_scale_wyvern',
    'mushoku_tensei:dragon_scale_red',
    'mushoku_tensei:dragon_scale_blue',
    'mushoku_tensei:dragon_scale_earth',
    'mushoku_tensei:dragon_scale_snow_drake',
    'mushoku_tensei:dragon_scale_snow_dragon',
)

# scale item by creature kind (DragonScale.of)
SCALE_ITEM = {
    'wyvern': 'wyvern',
    'red_dragon': 'red',
    'blue_dragon': 'blue',
    'earth_dragon': 'earth',
    'snow_drake': 'snow_drake',
    'snow_dragon': 'snow_dragon',
}


def stone_drop(rank: str) -> tuple[str, float] | None:
    """(stone item, chance) that a creature of this rank drops one, or None."""
    if rank in ('S', 'A'):
        return HIGH, 1.0
    if rank in ('C', 'B'):
        return GREATER, 1.0
    if rank in ('E', 'F'):
        return LESSER, 0.5
    return None


def ranks_between(low: str, high: str) -> tuple:
    """Every rank from `low` to `high` inclusive, as Mineshoku rolls them (taken as equally likely)."""
    a, b = RANK_ORDER.index(low), RANK_ORDER.index(high)
    return RANK_ORDER[min(a, b) : max(a, b) + 1]


def expected_code_drops(creature: str, entry: dict | None, emc: EmcValues) -> float:
    """Expected EMC per kill of the drops Mineshoku adds in code. `creature` is the id without its namespace, `entry` its mob_ranks.json row."""
    assert entry is not None
    ranks = ranks_between(entry['min'], entry['max'])
    total = 0.0
    for rank in ranks:
        value = 0.0
        stone = stone_drop(rank)
        if stone:
            value += stone[1] * emc.of(stone[0])
        if entry['shape'] == 'DRAGON':
            scale = SCALE_ITEM.get(creature)
            value += BONES_PER_KILL * emc.of(DRAGON_BONE)
            if scale:
                value += SCALES_PER_KILL.get(rank, 0) * emc.of('mushoku_tensei:dragon_scale_' + scale)
        total += value
    return total / len(ranks)


def code_drop_chances(creature: str, entry: dict | None) -> dict[str, float]:
    """{item: chance} that a wild kill of this creature drops the item, over the ranks it may roll (the scale item only for dragons)."""
    assert entry is not None
    ranks = ranks_between(entry['min'], entry['max'])
    chances: dict[str, float] = {}
    for rank in ranks:
        stone = stone_drop(rank)
        if stone:
            chances[stone[0]] = chances.get(stone[0], 0) + stone[1] / len(ranks)
        if entry['shape'] == 'DRAGON':
            chances[DRAGON_BONE] = chances.get(DRAGON_BONE, 0) + 1 / len(ranks)
            scale = SCALE_ITEM.get(creature)
            if scale and SCALES_PER_KILL.get(rank, 0) > 0:
                item = 'mushoku_tensei:dragon_scale_' + scale
                chances[item] = chances.get(item, 0) + 1 / len(ranks)
    return chances
