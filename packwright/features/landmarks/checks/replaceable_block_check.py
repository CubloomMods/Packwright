"""World generation puts ores and dirt into some blocks."""

from collections import Counter
from collections.abc import Collection

from packwright.features.landmarks.model import Landmark, Template


class ReplaceableBlockCheck:
    """A building must not use the blocks generation replaces."""

    def __init__(self, names: Collection[str]) -> None:
        """Refuse the blocks in `names`."""
        self.names = frozenset(names)

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """How many of each refused block the building holds."""
        counts = Counter(state.name for state in template.blocks.values() if state.name in self.names)
        return [f'{count} blocks of {name}, which generation replaces' for name, count in sorted(counts.items())]
