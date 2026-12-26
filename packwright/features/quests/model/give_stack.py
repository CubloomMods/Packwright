from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class GiveStack(Reward):
    """An item with data components, e.g. a spell tome for one specific spell."""

    item: str
    components: dict
    count: int = 1
