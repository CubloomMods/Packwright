from dataclasses import dataclass


@dataclass(frozen=True)
class Rank:
    """One spell rank: what the player needs to reach it and what the pack charges for it."""

    name: str  # rank as Mineshoku calls it, from elementary to god
    proficiency: int  # practice in a school, earned by casting, needed for the rank
    knowledge: int  # Knowledge in a school at which this rank's spells open
    previous_knowledge: int  # the previous rank's threshold (0 for the first rank)
    per_knowledge: float  # EMC for each Knowledge point of this rank's Study
    spell_price: int  # EMC for one spell of this rank

    @property
    def knowledge_span(self) -> float:
        """Knowledge between the previous rank's threshold and this one."""
        return self.knowledge - self.previous_knowledge

    @property
    def study_total(self) -> int:
        """Study for the whole rank, for a player who starts it with nothing."""
        return round(self.knowledge_span * self.per_knowledge)

    def study_price(self, have: int) -> int:
        """Study for a player who has `have` Knowledge: only what is missing, rounded up like the shop does."""
        missing = self.knowledge - max(have, self.previous_knowledge)
        return 0 if missing <= 0 else max(1, int(-(-(missing * self.per_knowledge - 1e-9) // 1)))
