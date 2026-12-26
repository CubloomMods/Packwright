from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward
from packwright.features.quests.model.reward_income import RewardIncome
from packwright.shared.emc_values import EmcValues


@dataclass
class Give(Reward):
    """Rewards a plain item."""

    item: str  # id of the item
    count: int = 1  # how many are given

    def income(self, emc: EmcValues) -> RewardIncome:
        """The item's own EMC, for each one given."""
        return RewardIncome('item', emc.of(self.item) * self.count)
