"""What the validator needs from a mod's rewards."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from packwright.features.quests.model import Reward


class RewardCheck(Protocol):
    """Checks the rewards one mod adds."""

    def problem(self, reward: Reward) -> str | None:
        """What is wrong with this reward, or None when it is fine or not this mod's."""
