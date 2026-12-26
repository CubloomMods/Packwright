"""Quest rewards as income: what the quest book pays and, by the chapter windows, roughly when.

Every reward that is worth EMC counts: vouchers at face value and items at their ProjectE value, paid as lumps. A Deed is not money: it
gives a generator, so it is a grant that raises passive income from that moment. Compasses and sigils are worth nothing here. A chapter's quests are done in the order they unlock inside the chapter's window (an estimate).
"""

from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Quest, Reward
    from packwright.shared.emc_values import EmcValues
from dataclasses import dataclass

from packwright.features.quests import model as M


@dataclass(frozen=True)
class RewardEvent:
    """One quest reward that pays, with the hour it is reached."""

    hour: float
    emc: int
    chapter: str
    quest: str
    kind: str  # voucher, item or deed
    generator: str = ''  # for a deed: which generator it gives (emc is 0)


class RewardSchedule:
    """When the quest book pays out, for the simulator."""

    def __init__(
        self,
        chapters: Sequence[Chapter],
        emc_values: EmcValues,
        generators: Sequence,
        windows: dict,
    ) -> None:
        self.chapters, self.emc, self.windows = list(chapters), emc_values, windows
        self.generator_ids = [g.id for g in generators]

    def _value(self, reward: Reward) -> tuple:
        """(kind, emc, generator) of one reward; kind None means it is worth nothing."""
        if isinstance(reward, M.Voucher):
            return 'voucher', reward.emc, ''
        if isinstance(reward, (M.Give, M.GiveStack)):
            return 'item', self.emc.of(reward.item) * reward.count, ''
        if isinstance(reward, M.Deed):
            return 'deed', 0, reward.generator
        return None, 0, ''

    @staticmethod
    def _unlock_order(quests: Sequence[Quest]) -> list[str]:
        """Quest keys in the order they unlock: by length of the longest chain of dependencies, then as written."""
        deps = {q.key: q.deps for q in quests}
        depth = {}

        def of(key: str) -> int:
            if key not in depth:
                depth[key] = 1 + max((of(d) for d in deps.get(key, ())), default=-1)
            return depth[key]

        return [q.key for q in sorted(quests, key=lambda q: (of(q.key), quests.index(q)))]

    def events(self) -> list:
        """Every paying reward, in time order."""
        out = []
        for chapter in self.chapters:
            quests = chapter.quests()
            paid = [(q, [self._value(r) for r in q.rewards]) for q in quests]
            if not any(emc or kind == 'deed' for _, values in paid for kind, emc, _ in values):
                continue
            if chapter.key not in self.windows:
                raise ValueError('chapter %s pays EMC but has no window' % chapter.key)
            window, order = self.windows[chapter.key], self._unlock_order(quests)
            for quest, values in paid:
                hour = window.start + window.duration * (order.index(quest.key) + 1) / len(order)
                for kind, emc, generator in values:
                    if emc or kind == 'deed':
                        out.append(RewardEvent(hour, emc, chapter.key, quest.key, kind, generator))
        return sorted(out, key=lambda e: (e.hour, e.chapter, e.quest))

    def lumps(self) -> list:
        """(minute, emc) for the simulator: rewards of the same minute are added together."""
        merged: dict[float, int] = {}
        for event in self.events():
            if event.emc:
                merged[event.hour * 60] = merged.get(event.hour * 60, 0) + event.emc
        return sorted(merged.items())

    def grants(self) -> list:
        """(minute, generator index) for every Deed, in time order."""
        return [(e.hour * 60, self.generator_ids.index(e.generator)) for e in self.events() if e.kind == 'deed']

    def totals(self) -> dict:
        """EMC paid per chapter and kind (deeds count as how many generators they give)."""
        out: dict = {}
        for event in self.events():
            kinds = out.setdefault(event.chapter, {})
            kinds[event.kind] = kinds.get(event.kind, 0) + (1 if event.kind == 'deed' else event.emc)
        return out
