"""One creature of the Bestiary that has a Summoning Sigil."""

from collections.abc import Sequence
from dataclasses import dataclass

from packwright.integrations.equivalent_access.kill_milestone import KillMilestone


@dataclass(frozen=True)
class BestiaryCreature:
    """Its id and what differs from the mod's automatic settings."""

    # The entity id, such as `mod:wolf`.
    id: str
    # Replaces the Bestiary's milestones; empty keeps them.
    milestones: Sequence[KillMilestone] = ()
    # Counts as a boss, which unlocks its sigil after fewer kills.
    boss: bool = False
