import json
import tempfile
import unittest
from pathlib import Path

from packwright.shared.registry import Registry, StaleRegistryError


def write_dumps(
    directory: Path,
    items: object = ('minecraft:stone',),
    structures: object = ('minecraft:village_plains',),
    entities: object = ('minecraft:zombie',),
) -> None:
    """Writes the id dump files a registry reads."""
    (directory / 'all_items.json').write_text(json.dumps({'items': list(items)}))
    (directory / 'structure_ids.txt').write_text('\n'.join(structures))
    (directory / 'entity_ids.txt').write_text('\n'.join(entities))


class RegistryTests(unittest.TestCase):
    """Class Registry behaves correctly"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_loads_all_three_dumps(self) -> None:
        write_dumps(self.dir)
        reg = Registry.load(self.dir)
        self.assertTrue(reg.has_item('minecraft:stone'))
        self.assertIn('minecraft:village_plains', reg.structures)
        self.assertIn('minecraft:zombie', reg.entities)

    def test_extra_items_count_as_items(self) -> None:
        write_dumps(self.dir)
        reg = Registry.load(self.dir, extra_items=['addon:thing'])
        self.assertTrue(reg.has_item('addon:thing'))
        self.assertFalse(reg.has_item('addon:other'))

    def test_stale_dumps_are_rejected_with_the_offending_ids(self) -> None:
        write_dumps(self.dir, entities=('minecraft:zombie', 'create:contraption'), structures=('ae2:meteor',))
        with self.assertRaises(StaleRegistryError) as caught:
            Registry.load(self.dir, removed_namespaces=['create', 'ae2'])
        self.assertIn('create:contraption', str(caught.exception))
        self.assertIn('ae2:meteor', str(caught.exception))

    def test_removed_namespaces_only_match_whole_namespaces(self) -> None:
        write_dumps(self.dir, items=('creatembly:thing',))
        Registry.load(self.dir, removed_namespaces=['create'])  # must not raise

    def test_ids_in_namespaces_is_sorted(self) -> None:
        write_dumps(self.dir, items=('b:x', 'a:y', 'c:z'))
        self.assertEqual(Registry.load(self.dir).ids_in_namespaces(['a', 'b']), ['a:y', 'b:x'])


if __name__ == '__main__':
    unittest.main()
