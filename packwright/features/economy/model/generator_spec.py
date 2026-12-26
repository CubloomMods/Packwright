from dataclasses import dataclass


@dataclass(frozen=True)
class GeneratorSpec:
    """A generator the player buys with EMC, which then pays EMC every minute."""

    id: str  # name the config files use for it
    name: str  # name the player sees
    icon: str  # item drawn next to it
    base_cost: int  # EMC for the first one bought
    income_per_minute: int  # EMC each one pays every minute
    cost_growth: float = 1.25  # each purchase multiplies the price by this

    def __post_init__(self) -> None:
        """Refuses a free generator, one that pays nothing, or a price that would fall with each purchase."""
        if self.base_cost <= 0 or self.income_per_minute <= 0 or self.cost_growth < 1:
            raise ValueError('generator %s: cost and income must be positive and growth >= 1' % self.id)
