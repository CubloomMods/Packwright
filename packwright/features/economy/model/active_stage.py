from dataclasses import dataclass


@dataclass(frozen=True)
class ActiveStage:
    """What an adventuring player earns per hour of play once they have reached `from_hour`: mining, kills, relics."""

    name: str
    from_hour: float
    hauls: tuple

    def emc_per_hour(self, efficiency: float) -> float:
        """`efficiency` is the share of an hour actually spent hauling (the rest is building, travelling, dying)."""
        return sum(h.emc_per_hour for h in self.hauls) * efficiency
