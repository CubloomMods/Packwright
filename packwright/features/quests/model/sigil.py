from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Sigil(Reward):
    """Give a one-time summoning sigil."""

    entity: str  # must be on config/equivalent_access/summon.json
