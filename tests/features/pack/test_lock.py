import json
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.pack.lock import read_lock
from tests.features.pack.pack_fixture import PackFixture, fake_file, fake_project


class LockTests(PackFixture):
    """Class Lock behaves correctly"""

    def test_picks_newest_file_for_this_minecraft_version_and_loader(self) -> None:
        rows = self.lock('alpha core\n')
        self.assertEqual(rows[0].file_id, 2)  # not the newer Fabric or 1.20 files
        self.assertEqual(rows[0].sides, ('Client', 'Server'))

    def test_pin_is_honoured_and_a_bad_pin_is_an_error(self) -> None:
        self.assertEqual(self.lock('alpha core 1\n')[0].file_id, 1)
        with self.assertRaises(LookupError):
            self.lock('alpha core 3\n')  # file 3 is Fabric-only

    def test_mod_without_a_compatible_file_is_an_error(self) -> None:
        self.cache(
            'gamma', fake_project(30, 'Gamma', [fake_file(9, 'g.jar', '2026-01-01', versions=('1.20.1', 'Forge'))])
        )
        with self.assertRaises(LookupError):
            self.lock('gamma core\n')

    def test_lock_records_a_pin_only_for_a_pinned_mod(self) -> None:
        self.lock('alpha core 1\nbeta qol\n')
        rows = json.loads(Path(self.root, 'pack/mods.lock.json').read_text(encoding='utf-8'))
        self.assertEqual([row.get('pin') for row in rows], [1, None])
        self.assertNotIn('pin', rows[1])

    def test_read_lock_with_sides_that_are_not_text_raises(self) -> None:
        self.lock('alpha core\n')
        path = Path(self.root, 'pack/mods.lock.json')
        path.write_text(path.read_text(encoding='utf-8').replace('"Client"', 'null'), encoding='utf-8')
        with self.assertRaises(InvalidDataError):
            read_lock(self.config)

    def test_read_lock_with_conflict_markers_raises_a_packwright_error(self) -> None:
        self.put('pack/mods.lock.json', '<<<<<<< HEAD\n[]\n')
        with self.assertRaises(InvalidDataError):
            read_lock(self.config)
