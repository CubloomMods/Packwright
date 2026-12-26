from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Scroll(Reward):
    """Rewards a scroll that teaches the player how to create a set of items from EMC."""

    knowledge_set: str  # set of items the scroll teaches
