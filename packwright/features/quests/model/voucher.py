from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Voucher(Reward):
    """Give an EMC voucher."""

    emc: int
