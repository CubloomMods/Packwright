"""Checks the rewards that hand out Equivalent Access items."""

from collections.abc import Iterable, Sequence

from packwright.features.quests.model import Reward
from packwright.integrations.equivalent_access.rewards import Compass, Keepsake, Sigil
from packwright.shared.registry import Registry


class EquivalentAccessRewardCheck:
    """A RewardCheck for compasses, keepsakes and sigils."""

    def __init__(self, registry: Registry, generators: Sequence = (), summonable: Iterable[str] = ()) -> None:
        """`generators` are the pack's generators; `summonable` the creature names a sigil may summon."""
        self.registry = registry
        self.generator_ids = {g.id for g in generators}
        self.summonable = set(summonable)

    def problem(self, reward: Reward) -> str | None:
        """Names a sigil, keepsake or compass that points at something not allowed or not there."""
        if isinstance(reward, Sigil) and reward.entity.split(':')[1] not in self.summonable:
            return 'sigil %s is not summonable (economy/data.py SUMMONABLE)' % reward.entity
        if isinstance(reward, Keepsake) and reward.generator not in self.generator_ids:
            return 'keepsake for unknown generator %s' % reward.generator
        if (
            isinstance(reward, Compass)
            and not reward.target.startswith('#')
            and reward.target not in self.registry.structures
        ):
            return 'compass target %s is not a known structure' % reward.target
        return None
