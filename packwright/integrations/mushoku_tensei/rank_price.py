from dataclasses import dataclass


@dataclass(frozen=True)
class RankPrice:
    """What the pack charges for one magic rank: per Knowledge point of its Study, and for one spell of it."""

    name: str  # rank the prices are for
    per_knowledge: float  # EMC for each Knowledge point of study
    spell_price: int  # EMC for one spell of the rank
