from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:
    """The player's EMC and income at one minute."""

    minute: float
    balance: float
    income_per_minute: float  # passive income only (generators and the base income)
