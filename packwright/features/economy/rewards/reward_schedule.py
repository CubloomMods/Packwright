from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Quest
    from packwright.shared.emc_values import EmcValues
from packwright.features.economy.rewards.reward_event import RewardEvent


class RewardSchedule:
    """When the quest book pays out, for the simulator."""

    def __init__(
        self,
        chapters: Sequence[Chapter],
        emc_values: EmcValues,
        generators: Sequence,
        windows: dict,
    ) -> None:
        """`windows` says in which hours of play each paying chapter is done."""
        self.chapters, self.emc, self.windows = list(chapters), emc_values, windows
        self.generator_ids = [g.id for g in generators]

    @staticmethod
    def _unlock_order(quests: Sequence[Quest]) -> list[str]:
        """Quest keys in the order they unlock: by length of the longest chain of dependencies, then as written."""
        deps = {q.key: q.deps for q in quests}
        depth = {}

        def of(key: str) -> int:
            """How many quests must be done before this one can start."""
            if key not in depth:
                depth[key] = 1 + max((of(d) for d in deps.get(key, ())), default=-1)
            return depth[key]

        return [q.key for q in sorted(quests, key=lambda q: (of(q.key), quests.index(q)))]

    def events(self) -> list:
        """Every reward worth EMC, with the estimated hour the player gets it.

        Raises if a paying chapter has no time window.
        """
        out = []
        for chapter in self.chapters:
            quests = chapter.quests()
            paid = [
                (q, [i for i in (r.income(self.emc) for r in q.rewards) if i and (i.emc or i.generator)])
                for q in quests
            ]
            if not any(incomes for _, incomes in paid):
                continue
            if chapter.key not in self.windows:
                raise ValueError('chapter %s pays EMC but has no window' % chapter.key)
            window, order = self.windows[chapter.key], self._unlock_order(quests)
            for quest, incomes in paid:
                hour = window.start + window.duration * (order.index(quest.key) + 1) / len(order)
                out += [RewardEvent(hour, i.emc, chapter.key, quest.key, i.kind, i.generator) for i in incomes]
        return sorted(out, key=lambda e: (e.hour, e.chapter, e.quest))

    def lumps(self) -> list:
        """(minute, emc) for the simulator: rewards of the same minute are added together."""
        merged: dict[float, int] = {}
        for event in self.events():
            if event.emc:
                merged[event.hour * 60] = merged.get(event.hour * 60, 0) + event.emc
        return sorted(merged.items())

    def grants(self) -> list:
        """(minute, generator index) for every Keepsake, in time order."""
        return [(e.hour * 60, self.generator_ids.index(e.generator)) for e in self.events() if e.generator]

    def totals(self) -> dict:
        """EMC paid per chapter and kind (keepsakes count as how many generators they give)."""
        out: dict = {}
        for event in self.events():
            kinds = out.setdefault(event.chapter, {})
            kinds[event.kind] = kinds.get(event.kind, 0) + (1 if event.generator else event.emc)
        return out
