"""The conditions the Library's rows share: Mineshoku's numbers read from the player's saved data (fact ids: mineshoku/native_rules.py)."""

from packwright.integrations.equivalent_access import conditions
from packwright.integrations.mushoku_tensei.constants import MANALESS_ORIGIN
from packwright.integrations.mushoku_tensei.native_rules import FactIds

# The row beside the buy button fits about sixteen characters: "<school> prof 2000". Long school names are shortened for it.
SHORT_SCHOOL = {'healing': 'Heal', 'detoxification': 'Detox', 'barrier': 'Barr', 'summoning': 'Summon'}


class LibraryConditions:
    """The Library's requirements, with the words the player reads."""

    def __init__(self, labels: dict[str, str]) -> None:
        """Takes each school's id and the name players see."""
        self.label = labels  # school id -> display name

    def short(self, school: str) -> str:
        """The school name that fits beside a buy button."""
        return SHORT_SCHOOL.get(school, self.label[school])

    def proficiency(self, school: str, minimum: float) -> dict:
        """Requires practice in a school, worded for the shop screen."""
        return conditions.at_least(
            FactIds.proficiency(school),
            minimum,
            label='%s proficiency' % self.label[school],
            short='%s prof' % self.short(school),
        )

    def knowledge(self, school: str, minimum: float) -> dict:
        """Requires study of a school, worded for the shop screen."""
        return conditions.at_least(
            FactIds.knowledge(school),
            minimum,
            label='%s Knowledge (use Study)' % self.label[school],
            short='%s know' % self.short(school),
        )

    def can_cast(self) -> dict:
        """Players of the manaless origin cannot cast at all, so nothing in the Library is for them."""
        return conditions.below(FactIds.ORIGIN, MANALESS_ORIGIN, label='Your origin cannot use magic', short='No mana')
