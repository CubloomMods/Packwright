"""Economy rules for quest rewards, checked over the whole book (a reward in one chapter can spoil a quest in another).

An ERROR is a reward that defeats what a quest asks for: an item that completes a quest the player has not reached, or a sigil that summons
the next required kill. A WARNING is worth a look: partial overlap, a retry sigil, a very valuable item, the same reward given twice.
`data/reward_ratchet.txt` lists the errors that exist today; a new error fails the build and a listed one that is gone must be removed.
"""

from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Give, GiveStack, Quest, Sigil
    from packwright.shared.emc_values import EmcValues
from dataclasses import dataclass
from pathlib import Path

from packwright.features.quests import model as M


@dataclass(frozen=True)
class Finding:
    """One reward that breaks a rule of the economy."""

    kind: str
    where: str
    other: str
    text: str

    @property
    def key(self) -> str:
        """Stable name of the finding, as the ratchet file lists it."""
        return '%s: %s -> %s' % (self.kind, self.where, self.other)


@dataclass(frozen=True)
class PolicyReport:
    """The errors and warnings of one check."""

    errors: tuple
    warnings: tuple

    def unexpected(self, ratchet: set[str]) -> list:
        """Errors the ratchet does not allow."""
        return [f for f in self.errors if f.key not in ratchet]

    def stale(self, ratchet: set[str]) -> list[str]:
        """Ratchet lines that no longer happen."""
        return sorted(set(ratchet) - {f.key for f in self.errors})


def read_ratchet(path: Path) -> set[str]:
    """The tolerated errors: one finding key per line, `#` starts a comment."""
    return {
        line.strip()
        for line in Path(path).read_text(encoding='utf-8').splitlines()
        if line.strip() and not line.startswith('#')
    }


class RewardPolicy:
    """Economy rules over the whole quest book."""

    def __init__(self, emc_values: EmcValues, item_warn_emc: int) -> None:
        self.emc, self.item_warn_emc = emc_values, item_warn_emc

    def check(self, chapters: Sequence[Chapter]) -> PolicyReport:
        """Check every reward of the chapters."""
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
