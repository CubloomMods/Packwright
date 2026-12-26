"""What the policy needs from a mod's reward rules."""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from packwright.features.quests.model import Reward
    from packwright.features.quests.reward_policy.finding import Finding
    from packwright.features.quests.reward_policy.reward_context import RewardContext


class RewardRule(Protocol):
    """Judges the rewards one mod adds."""

    def judge(self, reward: Reward, context: RewardContext) -> tuple[list[Finding], list[Finding]]:
        """The errors and the warnings this reward causes; both empty when it is not this mod's."""
