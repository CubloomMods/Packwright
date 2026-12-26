"""What a training sigil costs: a little less than the creature is expected to drop as a summon (where Mineshoku's code drops come less often),
so a sigil is a small win on average and never a loss. The Guild bounty of a kill quest plays no part: it is paid once and a sigil only
unlocks after a first kill."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.shared.emc_values import EmcValues


def table_value(pools: list, emc: EmcValues) -> float:
    """Expected EMC of one kill from a dumped loot table (data/mob_loot.json); `emc` is an EmcValues."""
    total = 0.0
    for pool in pools:
        weight = sum(e['weight'] for e in pool['entries'])
        if not weight:
            continue
        per_roll = (
            sum(e['weight'] * (e['min'] + e['max']) / 2 * emc.of(e['item']) for e in pool['entries'] if e['item'])
            / weight
        )
        total += pool['rolls'] * per_roll
    return total
