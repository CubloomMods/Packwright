from dataclasses import dataclass


@dataclass(frozen=True)
class GeneratorSpec:
    """A virtual Estate generator (Equivalent Access generators.json)."""

    id: str
    name: str
    icon: str
    base_cost: int
    income_per_minute: int
    cost_growth: float = 1.25

    def __post_init__(self) -> None:
        if self.base_cost <= 0 or self.income_per_minute <= 0 or self.cost_growth < 1:
            raise ValueError('generator %s: cost and income must be positive and growth >= 1' % self.id)
