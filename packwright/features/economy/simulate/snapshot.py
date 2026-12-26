from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:
    """What the simulated player had at one moment: time, saved EMC and generator income."""

    minute: float  # minutes of play so far
    balance: float  # EMC saved and not yet spent
    income_per_minute: float  # passive income only (generators and the base income)
