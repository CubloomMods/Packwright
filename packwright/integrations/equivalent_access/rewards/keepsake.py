from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward
from packwright.features.quests.model.reward_income import RewardIncome
from packwright.shared.emc_values import EmcValues


@dataclass
class Keepsake(Reward):
    """Rewards one free generator."""

    generator: str  # id from config/equivalent_access/generators.json

    def income(self, emc: EmcValues) -> RewardIncome:
        """No EMC at once: one generator, free."""
        return RewardIncome('keepsake', 0, self.generator)
