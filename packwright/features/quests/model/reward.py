"""The parent of every reward."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model.reward_income import RewardIncome
    from packwright.shared.emc_values import EmcValues


class Reward:
    """The parent of everything a quest can hand to the player."""

    def income(self, emc: EmcValues) -> RewardIncome | None:
        """What this reward adds to the player's EMC, or None when it cannot be turned into EMC."""
        return None
