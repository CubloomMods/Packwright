from dataclasses import dataclass


@dataclass(frozen=True)
class Haul:
    """Something a player brings home and burns: `per_hour` of `item`, each worth `emc` (the ProjectE value in this pack)."""

    item: str
    emc: int
    per_hour: float

    @property
    def emc_per_hour(self) -> float:
        """The EMC this loot is worth in an hour, if the player brings all of it home."""
        return self.emc * self.per_hour
