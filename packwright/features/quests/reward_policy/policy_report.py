from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from dataclasses import dataclass


@dataclass(frozen=True)
class PolicyReport:
    """What the reward rules found: errors that stop the build and warnings that do not."""

    errors: tuple  # findings that stop the build
    warnings: tuple  # findings that are only shown

    def unexpected(self, ratchet: set[str]) -> list:
        """The errors not already accepted in the ratchet file."""
        return [f for f in self.errors if f.key not in ratchet]

    def stale(self, ratchet: set[str]) -> list[str]:
        """Accepted errors that no longer happen, so their lines can be deleted."""
        return sorted(set(ratchet) - {f.key for f in self.errors})
