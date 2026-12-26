from typing import Protocol


class GeneratorSpec(Protocol):
    """A virtual generator as a pack declares it."""

    id: str
    name: str
    icon: str
    base_cost: int
    income_per_minute: float
    cost_growth: float
