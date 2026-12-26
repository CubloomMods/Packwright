from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Give, GiveStack, Quest, Sigil
    from packwright.shared.emc_values import EmcValues
from packwright.features.quests import model as M
from packwright.features.quests.reward_policy.finding import Finding
from packwright.features.quests.reward_policy.policy_report import PolicyReport


class RewardPolicy:
    """Finds rewards that spoil the economy, such as one that completes a later quest."""

    def __init__(self, emc_values: EmcValues, item_warn_emc: int) -> None:
        """`item_warn_emc` is the value above which an item reward gets a warning."""
        self.emc, self.item_warn_emc = emc_values, item_warn_emc

    def check(self, chapters: Sequence[Chapter]) -> PolicyReport:
        """Looks at every reward of the book and reports what breaks a rule."""
        quests = [(chapter.key, quest) for chapter in chapters for quest in chapter.quests()]
        ancestors = {chapter.key: self._ancestors(chapter.quests()) for chapter in chapters}
        item_tasks = [(c, q, t) for c, q in quests for t in q.tasks if isinstance(t, M.Item) and not t.crafted]
        kill_tasks = [(c, q, t) for c, q in quests for t in q.tasks if isinstance(t, M.Kill)]
        errors: list[Finding] = []
        warnings: list[Finding] = []
        given: dict[tuple, list[str]] = {}
        for chapter_key, quest in quests:
            where = '%s/%s' % (chapter_key, quest.key)
            for reward in quest.rewards:
                if isinstance(reward, (M.Give, M.GiveStack)):
                    self._item_reward(reward, chapter_key, quest, where, ancestors, item_tasks, errors, warnings)
                    given.setdefault((chapter_key, reward.item, reward.count), []).append(where)
                elif isinstance(reward, M.Sigil):
                    self._sigil(reward, chapter_key, quest, where, ancestors, kill_tasks, errors, warnings)
        for (_chapter_key, item, count), places in given.items():
            if len(places) > 1:
                warnings.append(
                    Finding(
                        'duplicate-reward',
                        places[0],
                        places[1],
                        '%s: %d x %s is also given by %s' % (places[0], count, item, ', '.join(places[1:])),
                    )
                )
        return PolicyReport(tuple(sorted(errors, key=lambda f: f.key)), tuple(sorted(warnings, key=lambda f: f.key)))

    @staticmethod
    def _ancestors(quests: Sequence[Quest]) -> dict:
        """For each quest, all the quests that must be done before it."""
        deps = {q.key: set(q.deps) for q in quests}
        out = {}
        for key in deps:
            seen, todo = set(), list(deps[key])
            while todo:
                d = todo.pop()
                if d not in seen:
                    seen.add(d)
                    todo.extend(deps.get(d, ()))
            out[key] = seen
        return out

    @staticmethod
    def _reached_first(chapter_key: str, quest: Quest, other_chapter: str, other_quest: Quest, ancestors: dict) -> bool:
        """True when the player must already have finished `other_quest` before `quest`'s reward exists."""
        return other_chapter == chapter_key and (
            other_quest.key == quest.key or other_quest.key in ancestors[chapter_key][quest.key]
        )

    def _item_reward(
        self,
        reward: Give | GiveStack,
        chapter_key: str,
        quest: Quest,
        where: str,
        ancestors: dict,
        item_tasks: list,
        errors: list,
        warnings: list,
    ) -> None:
        """Reports an item reward that fills a later quest's requirement or is worth too much."""
        for task_chapter, task_quest, task in item_tasks:
            if task.item != reward.item or self._reached_first(chapter_key, quest, task_chapter, task_quest, ancestors):
                continue
            other = '%s/%s' % (task_chapter, task_quest.key)
            if reward.count >= task.count:
                errors.append(
                    Finding(
                        'completes-later',
                        where,
                        other,
                        '%s: %d x %s completes the later quest %s on its own'
                        % (where, reward.count, reward.item, other),
                    )
                )
            else:
                warnings.append(
                    Finding(
                        'partial-overlap',
                        where,
                        other,
                        '%s: %d x %s counts towards %d required by %s'
                        % (where, reward.count, reward.item, task.count, other),
                    )
                )
        value = self.emc.of(reward.item) * reward.count
        if value > self.item_warn_emc:
            warnings.append(
                Finding(
                    'item-value',
                    where,
                    reward.item,
                    '%s: %d x %s is worth %s EMC' % (where, reward.count, reward.item, format(value, ',')),
                )
            )

    def _sigil(
        self,
        reward: Sigil,
        chapter_key: str,
        quest: Quest,
        where: str,
        ancestors: dict,
        kill_tasks: list,
        errors: list,
        warnings: list,
    ) -> None:
        """Reports a sigil that summons a creature a later quest asks the player to kill."""
        for kill_chapter, kill_quest, task in kill_tasks:
            if task.entity != reward.entity:
                continue
            other = '%s/%s' % (kill_chapter, kill_quest.key)
            if self._reached_first(chapter_key, quest, kill_chapter, kill_quest, ancestors):
                warnings.append(
                    Finding(
                        'sigil-retry',
                        where,
                        other,
                        '%s: the sigil summons %s again, which %s already required' % (where, reward.entity, other),
                    )
                )
            else:
                errors.append(
                    Finding(
                        'sigil-shortcut',
                        where,
                        other,
                        '%s: the sigil summons %s, which the later quest %s asks you to kill'
                        % (where, reward.entity, other),
                    )
                )
