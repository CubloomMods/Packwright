from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from dataclasses import dataclass


@dataclass(frozen=True)
class RewardEvent:
    """One quest reward that pays, with the hour it is reached."""

    hour: float  # hour of play at which the reward is reached
    emc: int  # EMC it pays, 0 for a free generator
    chapter: str  # chapter of the quest
    quest: str  # quest that gives it
    kind: str  # voucher, item or keepsake
    generator: str = ''  # for a keepsake: which generator it gives (emc is 0)
