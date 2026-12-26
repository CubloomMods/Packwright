from typing import Protocol


class GeneratorSpec(Protocol):
    """What a pack must provide to describe a generator."""

    id: str
    name: str
    icon: str
    base_cost: int
    income_per_minute: float
    cost_growth: float
