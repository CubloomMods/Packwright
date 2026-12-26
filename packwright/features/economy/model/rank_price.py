from dataclasses import dataclass


@dataclass(frozen=True)
class RankPrice:
    """What the pack charges for one magic rank: per Knowledge point of its Study, and for one spell of it."""

    name: str
    per_knowledge: float
    spell_price: int
