from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward
from packwright.features.quests.model.reward_income import RewardIncome
from packwright.shared.emc_values import EmcValues


@dataclass
class GiveStack(Reward):
    """An item with data components, such as a book with a particular content."""

    item: str  # id of the item
    components: dict  # extra data on the item, by component name
    count: int = 1  # how many are given

    def income(self, emc: EmcValues) -> RewardIncome:
        """The item's own EMC, for each one given."""
        return RewardIncome('item', emc.of(self.item) * self.count)
