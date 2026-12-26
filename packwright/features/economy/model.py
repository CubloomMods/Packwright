"""Typed economy definitions. The numbers live in data.py; generators and validators only read them."""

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


@dataclass(frozen=True)
class EmcMilestone:
    """Holding `emc` grants a knowledge set and completes a quest."""

    id: str
    emc: int
    knowledge_set: str
    chapter: str
    quest: str
    message: str


@dataclass(frozen=True)
class RankPrice:
    """What the pack charges for one magic rank: per Knowledge point of its Study, and for one spell of it."""

    name: str
    per_knowledge: float
    spell_price: int


@dataclass(frozen=True)
class Haul:
    """Something a player brings home and burns: `per_hour` of `item`, each worth `emc` (the ProjectE value in this pack)."""

    item: str
    emc: int
    per_hour: float

    @property
    def emc_per_hour(self) -> float:
        """EMC earned in an hour at full efficiency."""
        return self.emc * self.per_hour


@dataclass(frozen=True)
class ActiveStage:
    """What an adventuring player earns per hour of play once they have reached `from_hour`: mining, kills, relics."""

    name: str
    from_hour: float
    hauls: tuple

    def emc_per_hour(self, efficiency: float) -> float:
        """`efficiency` is the share of an hour actually spent hauling (the rest is building, travelling, dying)."""
        return sum(h.emc_per_hour for h in self.hauls) * efficiency


@dataclass(frozen=True)
class Playstyle:
    """One way of moving through magic: how many schools are mastered and how much Knowledge is found in treatises instead of bought."""

    name: str
    schools: int
    found_knowledge: int = 0  # Knowledge already in each mastered school from treatises found by exploring


@dataclass(frozen=True)
class ChapterWindow:
    """When a chapter's quests are done, in hours of play: from `start` over `duration`. An estimate of overlapping progress, not a rule."""

    start: float
    duration: float
