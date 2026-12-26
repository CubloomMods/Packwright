from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Scroll(Reward):
    """Give a Knowledge Scroll."""

    knowledge_set: str
