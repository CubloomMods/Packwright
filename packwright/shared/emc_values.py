"""What an item is worth in EMC: ProjectE's own value, unless a pack's custom_emc.json sets one."""

import json
from pathlib import Path


class EmcValues:
    """What each item is worth in EMC, so rewards and prices can be compared."""

    def __init__(self, values: dict[str, int]) -> None:
        """Takes a value for each item id."""
        self._values = dict(values)

    @classmethod
    def load(cls, baseline: Path, custom: Path) -> EmcValues:
        """Read ProjectE's baseline and the pack's custom values; custom wins."""
        values = {e['item']: e['emc'] for e in json.loads(Path(baseline).read_text(encoding='utf-8'))}
        values.update(
            {e['id']: e['emc'] for e in json.loads(Path(custom).read_text(encoding='utf-8')).get('entries', [])}
        )
        return cls(values)

    def of(self, item: str) -> int:
        """EMC of one item; 0 when the item has none (it cannot be transmuted)."""
        return self._values.get(item, 0)
