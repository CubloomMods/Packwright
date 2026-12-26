from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Voucher(Reward):
    """Rewards an item the player can redeem for EMC."""

    emc: int
