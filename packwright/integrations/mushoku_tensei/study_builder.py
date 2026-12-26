"""Study: buy the Knowledge a rank needs, one row per school and rank.

A row sets the school's Knowledge to the rank's threshold (`mineshoku magic knowledge <school> set <n>`) and charges only for what is missing, so
Knowledge from treatises or casting lowers the price. It is open from the previous rank's threshold (no skipping ranks) and once the school's
proficiency has reached the rank's, and closes when the threshold is reached (never buys more than the rank needs). The shop checks afterwards
that the Knowledge really is there and refunds otherwise.
"""

from collections.abc import Sequence

from packwright.integrations.equivalent_access import conditions, shops
from packwright.integrations.mushoku_tensei import commands, items
from packwright.integrations.mushoku_tensei.constants import ICON_TIERS
from packwright.integrations.mushoku_tensei.library_conditions import LibraryConditions
from packwright.integrations.mushoku_tensei.native_rules import FactIds


class StudyBuilder:
    """Builds the shop rows where players pay EMC to study a school of magic."""

    def __init__(self, ranks: Sequence, schools: Sequence[tuple[str, str, str]]) -> None:
        """Takes the ranks with their prices and the schools with their names."""
        self.ranks, self.label = ranks, {sid: label for sid, label, _ in schools}
        self.conditions = LibraryConditions(self.label)

    def requirements(self, school: str, index: int) -> list:
        """What a player needs before buying a rank's Study."""
        rank = self.ranks[index]
        out = [self.conditions.can_cast()]
        if rank.proficiency:
            out.append(self.conditions.proficiency(school, rank.proficiency))
        if rank.previous_knowledge:
            out.append(self.conditions.knowledge(school, rank.previous_knowledge))
        out.append(
            conditions.below(
                FactIds.knowledge(school),
                rank.knowledge,
                label='%s study already done' % rank.name.title(),
                short='Studied',
            )
        )
        return out

    def entry(self, school: str, index: int) -> dict:
        """The row that raises one school's knowledge to what one rank needs."""
        rank, name = self.ranks[index], self.label[school]
        fact = FactIds.knowledge(school)
        return shops.study_entry(
            entry_id='study_%s_%s' % (school, rank.name),
            category=school,
            name='Study: %s' % rank.name.title(),
            note='Study',
            details=['%s Knowledge up to %d' % (name, rank.knowledge)],
            price=shops.per_missing_price(rank.per_knowledge, fact, rank.knowledge),
            stack=items.treatise(school, min(index + 1, ICON_TIERS)),
            commands=[commands.set_knowledge(school, rank.knowledge)],
            requires=self.requirements(school, index),
            verify=[conditions.at_least(fact, rank.knowledge, label='%s Knowledge' % name)],
        )

    def entries(self, school: str) -> list:
        """All study rows of a school, lowest rank first."""
        return [self.entry(school, i) for i in range(len(self.ranks))]
