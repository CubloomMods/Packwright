from tests.features.pack.test_pack_fixture import PackFixture, fake_file, fake_project


class LockTests(PackFixture):
    """Class Lock behaves correctly"""

    def test_picks_newest_file_for_this_minecraft_version_and_loader(self) -> None:
        rows = self.lock('alpha core\n')
        self.assertEqual(rows[0]['fileID'], 2)  # not the newer Fabric or 1.20 files
        self.assertEqual(rows[0]['sides'], ['Client', 'Server'])

    def test_pin_is_honoured_and_a_bad_pin_is_an_error(self) -> None:
        self.assertEqual(self.lock('alpha core 1\n')[0]['fileID'], 1)
        with self.assertRaises(LookupError):
            self.lock('alpha core 3\n')  # file 3 is Fabric-only

    def test_mod_without_a_compatible_file_is_an_error(self) -> None:
        self.cache(
            'gamma', fake_project(30, 'Gamma', [fake_file(9, 'g.jar', '2026-01-01', versions=('1.20.1', 'Forge'))])
        )
        with self.assertRaises(LookupError):
            self.lock('gamma core\n')
