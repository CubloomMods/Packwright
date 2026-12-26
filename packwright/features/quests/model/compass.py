from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Compass(Reward):
    """Give a compass to a place."""

    target: str  # structure id or "#ns:tag"
