from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Give(Reward):
    """Give an item."""

    item: str
    count: int = 1
