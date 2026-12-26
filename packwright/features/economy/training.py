"""What a training sigil costs: a little less than the creature is expected to drop as a summon (where Mineshoku's code drops come less often),
so a sigil is a small win on average and never a loss. The Guild bounty of a kill quest plays no part: it is paid once and a sigil only
unlocks after a first kill."""

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter
    from packwright.shared.emc_values import EmcValues
from packwright.features.quests import model as M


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


class TrainingPrices:
    """What a Summoning Sigil costs, from what its creature is expected to drop."""

    def __init__(
        self,
        chapters: Sequence[Chapter],
        floor: int,
        loot_margin: float,
        code_keep: float,
        loot: dict | None = None,
        emc: EmcValues | None = None,
        ranks: dict | None = None,
        *,
        code_drops: Callable[..., float],
        namespace: str,
    ) -> None:
        self.floor, self.loot_margin, self.code_keep = floor, loot_margin, code_keep
        self.loot, self.emc, self.ranks = loot or {}, emc, ranks or {}
        self.code_drops = code_drops
        self.namespace = namespace
        self._bounty: dict[str, int] = {}
        for chapter in chapters:
            for quest in chapter.quests():
                paid = sum(r.emc for r in quest.rewards if isinstance(r, M.Voucher))
                for task in quest.tasks:
                    if isinstance(task, M.Kill):
                        self._bounty[task.entity] = self._bounty.get(task.entity, 0) + paid

    def bounty(self, creature: str) -> int:
        """EMC the quest book pays in all for killing this creature (the id without its namespace)."""
        return self._bounty.get(self.namespace + creature, 0)

    def wild_value(self, creature: str) -> float:
        """Expected EMC of one kill of a wild creature: the loot table plus everything Mineshoku adds in code, at the full rate."""
        if not self.emc:
            return 0
        pools = self.loot.get(self.namespace + creature)
        entry = self.ranks.get(self.namespace + creature)
        return (table_value(pools, self.emc) if pools else 0) + (
            self.code_drops(creature, entry, self.emc) if entry else 0
        )

    def expected_loot(self, creature: str) -> float:
        """Expected EMC of one kill of a summon: the loot table plus what Mineshoku adds in code by the rank the creature rolls, at the reduced rate."""
        if not self.emc:
            return 0
        pools = self.loot.get(self.namespace + creature)
        entry = self.ranks.get(self.namespace + creature)
        return (table_value(pools, self.emc) if pools else 0) + (
            self.code_keep * self.code_drops(creature, entry, self.emc) if entry else 0
        )

    def price(self, creature: str) -> int:
        """The sigil price of a creature, never below the floor."""
        return max(self.floor, int(self.expected_loot(creature) * self.loot_margin))
