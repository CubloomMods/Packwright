from dataclasses import dataclass


@dataclass(frozen=True)
class Haul:
    """Something a player brings home and burns: `per_hour` of `item`, each worth `emc` (its item value)."""

    item: str  # item the player brings home
    emc: int  # EMC one of them is worth
    per_hour: float  # how many are brought home in an hour

    @property
    def emc_per_hour(self) -> float:
        """The EMC this loot is worth in an hour, if the player brings all of it home."""
        return self.emc * self.per_hour
