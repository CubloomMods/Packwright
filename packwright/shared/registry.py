"""What exists in the game: the ids a quest (or any generator) may reference, loaded from id dumps taken from the real mod set.

Reusable across packs: pass your own data directory, extra item ids and the namespaces of mods you removed.
Layout of the data directory: all_items.json ({"items": [...]}), structure_ids.txt, entity_ids.txt, custom_stats.txt (whitespace separated ids;
custom_stats.txt is optional).
"""

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from packwright.core.errors import StaleRegistryError

DEFAULT_DIMENSIONS = frozenset({'minecraft:overworld', 'minecraft:the_nether', 'minecraft:the_end'})


@dataclass(frozen=True)
class Registry:
    """Every id that exists in the pinned mod set."""

    items: frozenset  # item ids in the game
    structures: frozenset  # structure ids in the game
    entities: frozenset  # creature ids in the game
    dimensions: frozenset = DEFAULT_DIMENSIONS  # dimension ids in the game
    stats: frozenset = frozenset()  # vanilla custom statistics, e.g. minecraft:interact_with_furnace
    extra_items: frozenset = frozenset()  # real items missing from the dump, e.g. those of a mod built in the same pack
    extra_structures: frozenset = frozenset()  # real structures missing from the dump, e.g. a data pack's own

    @classmethod
    def load(
        cls,
        data_dir: Path,
        extra_items: Iterable[str] = (),
        removed_namespaces: Iterable[str] = (),
        extra_structures: Iterable[str] = (),
    ) -> Registry:
        """Read the dumps; a dump with a removed mod raises."""

        def read_ids(name: str) -> frozenset[str]:
            """The ids listed in one dump file."""
            return frozenset((data_dir / name).read_text(encoding='utf-8').split())

        items = frozenset(json.loads((data_dir / 'all_items.json').read_text(encoding='utf-8'))['items'])
        stats = read_ids('custom_stats.txt') if (data_dir / 'custom_stats.txt').is_file() else frozenset()
        registry = cls(
            items,
            read_ids('structure_ids.txt') | frozenset(extra_structures),
            read_ids('entity_ids.txt'),
            stats=stats,
            extra_items=frozenset(extra_items),
            extra_structures=frozenset(extra_structures),
        )
        stale = registry.ids_in_namespaces(removed_namespaces)
        if stale:
            raise StaleRegistryError(
                'id dumps list %d ids of removed mods (re-dump or prune): %s'
                % (len(stale), ', '.join(sorted(stale)[:6]))
            )
        return registry

    def ids_in_namespaces(self, namespaces: Iterable[str]) -> list[str]:
        """The ids that belong to these mods."""
        wanted = set(namespaces)
        everything = self.items | self.structures | self.entities
        return sorted(i for i in everything if i.split(':')[0] in wanted)

    def has_item(self, item_id: str) -> bool:
        """Whether the game, with this pack's additions, has the item."""
        return item_id in self.items or item_id in self.extra_items
