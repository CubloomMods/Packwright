"""What an item is worth in EMC: the game's baseline value, unless a pack's own file sets one."""

import json
from pathlib import Path


class EmcValues:
    """What each item is worth in EMC, so rewards and prices can be compared."""

    def __init__(self, values: dict[str, int]) -> None:
        """Takes a value for each item id."""
        self._values = dict(values)

    @classmethod
    def load(cls, baseline: Path, custom: Path) -> EmcValues:
        """Read the baseline and the pack's own values; the pack's win."""
        values = {e['item']: e['emc'] for e in json.loads(Path(baseline).read_text(encoding='utf-8'))}
        values.update(
            {e['id']: e['emc'] for e in json.loads(Path(custom).read_text(encoding='utf-8')).get('entries', [])}
        )
        return cls(values)

    def of(self, item: str) -> int:
        """EMC of one item; 0 when the item has none (it cannot be transmuted)."""
        return self._values.get(item, 0)
