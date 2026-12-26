from packwright.features.pack.check import run_checks
from tests.features.pack.pack_fixture import PackFixture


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

    def test_run_checks_with_a_pin_the_lock_does_not_hold_reports_it(self) -> None:
        self.lock('alpha core\n')
        self.put('pack/mods.txt', 'alpha core 1\n')
        self.assertEqual(
            run_checks(self.config),
            ["'alpha' is pinned to file 1 but the lock file holds file 2 (run: packwright lock)"],
        )

    def test_run_checks_with_a_changed_category_reports_it(self) -> None:
        self.lock('alpha core\n')
        self.put('pack/mods.txt', 'alpha qol\n')
        self.assertEqual(
            run_checks(self.config),
            ["'alpha' is 'qol' in the mod list but 'core' in the lock file (run: packwright lock)"],
        )

    def test_run_checks_with_a_removed_pin_reports_it(self) -> None:
        self.lock('alpha core 2\n')
        self.put('pack/mods.txt', 'alpha core\n')
        self.assertEqual(
            run_checks(self.config),
            ["'alpha' is no longer pinned but the lock file was made with pin 2 (run: packwright lock)"],
        )

    def test_run_checks_with_a_pin_added_to_the_locked_file_reports_it(self) -> None:
        self.lock('alpha core\n')
        self.put('pack/mods.txt', 'alpha core 2\n')
        self.assertEqual(
            run_checks(self.config),
            ["'alpha' is pinned to file 2 but the lock file records no pin (run: packwright lock)"],
        )

    def test_run_checks_with_a_changed_pin_reports_it(self) -> None:
        self.lock('alpha core 2\n')
        self.put('pack/mods.txt', 'alpha core 1\n')
        self.assertEqual(
            run_checks(self.config),
            ["'alpha' is pinned to file 1 but the lock file holds file 2 (run: packwright lock)"],
        )
