"""What a reward adds to the player's EMC."""

from dataclasses import dataclass


@dataclass(frozen=True)
class RewardIncome:
    """What one reward is worth: EMC paid once, or a free generator that pays from then on."""

    kind: str  # how the report names it, for example item or voucher
    emc: int  # EMC paid once
    generator: str = ''  # id of a generator given for free, empty when none
