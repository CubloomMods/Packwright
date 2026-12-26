"""Drops heuristic ("pattern") values that cause exploits, so ProjectE derives those items from their recipes."""

from collections.abc import Iterable

from packwright.integrations.projecte.exploits import ExploitReport


class PatternDropper:
    """Drops heuristic ("pattern") values that cause exploits, so ProjectE derives those items from their recipes."""

    def __init__(self, sources: dict, already_dropped: Iterable[str] = ()) -> None:
        """Takes where each item's value came from, and the items already dropped by earlier rounds."""
        self.sources = sources
        self.dropped = set(already_dropped)

    def apply(self, report: ExploitReport) -> tuple:
        """Returns (newly dropped item ids, exploit lines that no pattern value explains)."""
        before = set(self.dropped)
        unexplained = []
        for line in report.lines:
            patterned = [o for o in line.outputs if self.sources.get(o, [None])[0] == 'pattern']
            self.dropped.update(patterned)
            if not patterned:
                unexplained.append(line)
        return sorted(self.dropped - before), unexplained
