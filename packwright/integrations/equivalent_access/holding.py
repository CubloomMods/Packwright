"""One Estate holding."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Holding:
    """What a holding costs and yields, and how its page looks."""

    # What owned holdings and deeds are saved under.
    id: str
    # About 16 letters fit the page.
    name: str
    # An item id.
    icon: str
    # What the first one costs.
    base_cost: int
    # Money each one yields a minute.
    income_per_minute: int
    # The picture of its page, `mod:name`.
    scene: str
    # Each next one costs this many times more.
    cost_growth: float = 1.07
    # The most a player can own.
    max_owned: int = 20
    # (owned, percent added, minutes stored) from each number owned.
    tiers: tuple[tuple[int, int, int], ...] = ()
