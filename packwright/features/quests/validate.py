"""Checks a quest book against what exists in the game and against the economy data. Collects problems; never raises."""

from collections.abc import Iterable, Iterator, Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Quest, Reward, Task
    from packwright.shared.registry import Registry
from packwright.features.quests import model as M


class Problems:
    """Collected validation messages, without repeats."""

    def __init__(self) -> None:
        self._messages: set[str] = set()

    def add(self, message: str) -> None:
        """Record a problem."""
        self._messages.add(message)

    def __bool__(self) -> bool:
        return bool(self._messages)

    def __iter__(self) -> Iterator[str]:
        return iter(sorted(self._messages))


class QuestValidator:
    """Checks that everything a chapter names exists and can be done."""

    def __init__(
        self,
        registry: Registry,
        problems: Problems,
        generators: Sequence = (),
        summonable: Iterable[str] = (),
        starting_items: Iterable[str] = (),
        spells: Iterable | None = None,
        conjured: Iterable[str] = (),
    ) -> None:
        self.registry = registry
        self.problems = problems
        self.generator_ids = {g.id for g in generators}
        self.summonable = set(summonable)
        self.starting_items = starting_items
        self.spells = spells  # None = do not check spell rewards
        self.conjured = conjured

    def check_chapter(self, chapter: Chapter, quests: Sequence[Quest]) -> None:
        """Add a problem for every mistake in the chapter."""
        keys = {quest.key for quest in quests}
        stat_quests = {quest.key for quest in quests if any(isinstance(t, M.Custom) for t in quest.tasks)}
        manual_quests = {quest.key for quest in quests if any(isinstance(t, M.Check) for t in quest.tasks)}
        self._item(chapter.key, 'chapter icon', chapter.icon)
        for quest in quests:
            where = '%s/%s' % (chapter.key, quest.key)
            for dep in quest.deps:
                if dep not in keys:
                    self.problems.add('%s: unknown dependency %s' % (where, dep))
                elif quest.key in stat_quests and dep in manual_quests:
                    self.problems.add(
                        '%s: completes itself from a statistic but depends on the manual quest %s; it could finish first and show as locked'
                        % (where, dep)
                    )
            self._item(where, 'icon', quest.icon)
            for task in quest.tasks:
                self._task(where, task)
            for reward in quest.rewards:
                self._reward(where, reward)

    def _item(self, where: str, what: str, item_id: str) -> None:
        if not self.registry.has_item(item_id):
            self.problems.add('%s: unknown item %s (%s)' % (where, item_id, what))

    def _task(self, where: str, task: Task) -> None:
        reg = self.registry
        if isinstance(task, M.Item):
            self._item(where, 'task', task.item)
            if task.item in self.conjured:
                self.problems.add('%s: %s is conjured by a spell, so holding it proves nothing' % (where, task.item))
            if task.item in self.starting_items and not task.crafted:
                self.problems.add('%s: %s is owned at login, so the task must be crafted=True' % (where, task.item))
        elif isinstance(task, M.Kill) and task.entity not in reg.entities:
            self.problems.add('%s: unknown entity %s' % (where, task.entity))
        elif isinstance(task, M.Structure) and task.structure not in reg.structures:
            self.problems.add('%s: unknown structure %s' % (where, task.structure))
        elif isinstance(task, M.Dimension) and task.dimension not in reg.dimensions:
            self.problems.add('%s: unknown dimension %s' % (where, task.dimension))
        elif isinstance(task, M.Stat) and task.stat not in reg.stats:
            self.problems.add('%s: unknown statistic %s' % (where, task.stat))
        elif isinstance(task, M.Interact):
            if task.kind == 'block' and not reg.has_item(task.target):
                self.problems.add('%s: cannot interact with unknown block %s' % (where, task.target))
            elif task.kind == 'entity_type' and task.target not in reg.entities:
                self.problems.add('%s: cannot interact with unknown entity %s' % (where, task.target))
            elif task.kind not in ('block', 'entity_type'):
                self.problems.add('%s: unsupported interaction kind %s' % (where, task.kind))

    def _reward(self, where: str, reward: Reward) -> None:
        if isinstance(reward, (M.Give, M.GiveStack)):
            self._item(where, 'reward', reward.item)
            if reward.item in self.conjured:
                self.problems.add('%s: %s is conjured by a spell, so it is not a reward' % (where, reward.item))
        elif isinstance(reward, M.Teach):
            if self.spells is not None and reward.spell not in self.spells:
                self.problems.add('%s: cannot teach unknown spell %s' % (where, reward.spell))
        elif isinstance(reward, M.Sigil) and reward.entity.split(':')[1] not in self.summonable:
            self.problems.add('%s: sigil %s is not summonable (economy/data.py SUMMONABLE)' % (where, reward.entity))
        elif isinstance(reward, M.Deed) and reward.generator not in self.generator_ids:
            self.problems.add('%s: deed for unknown generator %s' % (where, reward.generator))
        elif (
            isinstance(reward, M.Compass)
            and not reward.target.startswith('#')
            and reward.target not in self.registry.structures
        ):
            self.problems.add('%s: compass target %s is not a known structure' % (where, reward.target))
