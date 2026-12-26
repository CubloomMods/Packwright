"""Where a reward sits in the book, for a rule to judge it."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Quest


@dataclass(frozen=True)
class RewardContext:
    """One reward's place in the book and what the book asks for elsewhere."""

    chapter_key: str  # chapter of the reward
    quest: Quest  # quest that gives the reward
    where: str  # "chapter/quest", as findings name it
    ancestors: dict  # for each chapter and quest, the quests that must be done before it
    quests: list  # every (chapter key, quest) of the book

    def reached_first(self, other_chapter: str, other_quest: Quest) -> bool:
        """True when the player must already have finished `other_quest` before this reward exists."""
        return other_chapter == self.chapter_key and (
            other_quest.key == self.quest.key or other_quest.key in self.ancestors[self.chapter_key][self.quest.key]
        )
