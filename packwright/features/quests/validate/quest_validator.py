from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Quest, Reward, Task
    from packwright.features.quests.validate.reward_check import RewardCheck
    from packwright.shared.registry import Registry
from typing import TYPE_CHECKING

from packwright.features.quests import model as M

if TYPE_CHECKING:
    from packwright.features.quests.validate.problems import Problems


class QuestValidator:
    """Checks that everything a chapter names exists and can be done."""

    def __init__(
        self,
        registry: Registry,
        problems: Problems,
        starting_items: Iterable[str] = (),
        temporary_items: Iterable[str] = (),
        reward_checks: Sequence[RewardCheck] = (),
    ) -> None:
        """`temporary_items` are items that vanish again, so they prove nothing and are no reward.

        `reward_checks` check the rewards of the mods the pack uses.
        """
        self.registry = registry
        self.problems = problems
        self.starting_items = starting_items
        self.temporary_items = temporary_items
        self.reward_checks = reward_checks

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
        """Reports an item id that does not exist in the game."""
        if not self.registry.has_item(item_id):
            self.problems.add('%s: unknown item %s (%s)' % (where, item_id, what))

    def _task(self, where: str, task: Task) -> None:
        """Reports a task that names something missing or that the player cannot do."""
        reg = self.registry
        if isinstance(task, M.Item):
            self._item(where, 'task', task.item)
            if task.item in self.temporary_items:
                self.problems.add('%s: %s is temporary, so holding it proves nothing' % (where, task.item))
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
        """Reports a reward that names something missing or not allowed."""
        if isinstance(reward, (M.Give, M.GiveStack)):
            self._item(where, 'reward', reward.item)
            if reward.item in self.temporary_items:
                self.problems.add('%s: %s is temporary, so it is not a reward' % (where, reward.item))
        for check in self.reward_checks:
            found = check.problem(reward)
            if found:
                self.problems.add('%s: %s' % (where, found))
