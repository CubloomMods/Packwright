from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward
from packwright.features.quests.model.reward_income import RewardIncome
from packwright.shared.emc_values import EmcValues


@dataclass
class Voucher(Reward):
    """Rewards an item the player can redeem for EMC."""

    emc: int  # EMC the voucher gives when used

    def income(self, emc: EmcValues) -> RewardIncome:
        """The EMC written on the voucher."""
        return RewardIncome('voucher', self.emc)
