from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Compass(Reward):
    """Rewards a compass that leads to a structure."""

    target: str  # structure id or "#ns:tag"
