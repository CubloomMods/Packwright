"""Checks the rewards that teach Mineshoku spells."""

from collections.abc import Iterable

from packwright.features.quests.model import Reward
from packwright.integrations.mushoku_tensei.teach import Teach


class SpellRewardCheck:
    """A RewardCheck for taught spells."""

    def __init__(self, spells: Iterable[str]) -> None:
        """`spells` are the spell ids that exist in the game."""
        self.spells = spells

    def problem(self, reward: Reward) -> str | None:
        """Names a reward that teaches a spell the game does not have."""
        if isinstance(reward, Teach) and reward.spell not in self.spells:
            return 'cannot teach unknown spell %s' % reward.spell
        return None
