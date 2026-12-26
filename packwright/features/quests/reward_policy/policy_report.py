from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from dataclasses import dataclass


@dataclass(frozen=True)
class PolicyReport:
    """The errors and warnings of one check."""

    errors: tuple
    warnings: tuple

    def unexpected(self, ratchet: set[str]) -> list:
        """Errors the ratchet does not allow."""
        return [f for f in self.errors if f.key not in ratchet]

    def stale(self, ratchet: set[str]) -> list[str]:
        """Ratchet lines that no longer happen."""
        return sorted(set(ratchet) - {f.key for f in self.errors})
