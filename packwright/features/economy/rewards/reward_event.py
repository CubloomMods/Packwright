from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from dataclasses import dataclass


@dataclass(frozen=True)
class RewardEvent:
    """One quest reward that pays, with the hour it is reached."""

    hour: float
    emc: int
    chapter: str
    quest: str
    kind: str  # voucher, item or deed
    generator: str = ''  # for a deed: which generator it gives (emc is 0)
