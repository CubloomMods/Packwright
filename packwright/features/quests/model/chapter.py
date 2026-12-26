from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model.quest import Quest


class Chapter:
    """Base class: subclasses set the class attributes and implement quests()."""

    key = ''
    title = ''
    icon = 'minecraft:book'
    shape = 'circle'
    accent = (232, 192, 96)
    group = ''  # group key; '' = default group

    def quests(self) -> list[Quest]:
        """The quests of this chapter. Each chapter must provide them."""
        raise NotImplementedError

    def milestones(self) -> list:
        """Stat triggers that complete this chapter's Custom-task quests: (id, stat, value, quest_key, message)."""
        return []

    def detections(self) -> list:
        """Things in the player's saved data that complete this chapter's Custom-task quests: a list of Detection."""
        return []
