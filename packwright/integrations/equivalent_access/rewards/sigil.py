from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Sigil(Reward):
    """Rewards a single-use item that summons a creature."""

    entity: str  # must be on config/equivalent_access/summon.json
