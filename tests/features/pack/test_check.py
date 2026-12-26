from packwright.features.pack.check import run_checks
from tests.features.pack.test_pack_fixture import PackFixture


class CheckTests(PackFixture):
    """Class Check behaves correctly"""

    def test_detects_unlocked_mods_and_jars_in_overrides(self) -> None:
        self.lock('alpha core\n')
        self.put('pack/mods.txt', 'alpha core\nbeta qol\n')
        self.put('pack/overrides/mods/sneaky.jar', b'JAR')
        problems = run_checks(self.config)
        self.assertTrue(any("'beta'" in p for p in problems))
        self.assertTrue(any('sneaky.jar' in p for p in problems))

    def test_clean_pack_passes(self) -> None:
        self.lock('alpha core\nbeta qol\n')
        self.assertEqual(run_checks(self.config), [])
