from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Give(Reward):
    """Rewards a plain item."""

    item: str
    count: int = 1
