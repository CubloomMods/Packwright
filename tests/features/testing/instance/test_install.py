import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from packwright.core.errors import AmbiguousJarError, InstanceRunningError, MissingJarError
from packwright.features.testing.instance import (
    GameInstance,
    ProcessInfo,
)
from tests.features.testing.instance.fixtures import make_layout


class InstallTests(unittest.TestCase):
    """Class Install behaves correctly"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.layout = make_layout(self.root)
        self.stopped = lambda: []

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def instance(self, side: str, lister: Callable | None = None) -> object:
        """A server or client folder whose running processes the test decides."""
        directory = self.layout.server_dir if side == 'server' else self.layout.client_dir
        return GameInstance(self.layout, directory, side, lister or self.stopped)

    def names(self, folder: str) -> object:
        """The file names in a folder, sorted."""
        return sorted(p.name for p in folder.glob('*.jar'))

    def test_server_skips_client_only_mods_and_adds_own_jars(self) -> None:
        self.instance('server').install_mods()
        self.assertEqual(self.names(self.layout.server_dir / 'mods'), ['addon-1.0.jar', 'both.jar', 'srv.jar'])

    def test_client_gets_every_mod(self) -> None:
        count = self.instance('client').install_mods()
        self.assertEqual(count, 4)
        self.assertEqual(
            self.names(self.layout.client_game_dir / 'mods'), ['addon-1.0.jar', 'both.jar', 'srv.jar', 'ui.jar']
        )

    def test_stale_jars_are_removed(self) -> None:
        mods = self.layout.server_dir / 'mods'
        mods.mkdir(parents=True)
        (mods / 'old.jar').write_text('stale')
        self.instance('server').install_mods()
        self.assertNotIn('old.jar', self.names(mods))

    def test_missing_cache_jar_is_a_clear_error(self) -> None:
        (self.layout.jar_cache / '1-both.jar').unlink()
        with self.assertRaises(MissingJarError) as caught:
            self.instance('server').install_mods()
        self.assertIn('packwright fetch', str(caught.exception))

    def test_a_pattern_matching_two_jars_is_refused(self) -> None:
        (self.root / 'own' / 'addon-2.0.jar').write_text('newer')
        with self.assertRaises(AmbiguousJarError) as caught:
            self.instance('server').install_mods()
        self.assertIn('addon-2.0.jar', str(caught.exception))

    def test_a_pattern_matching_nothing_is_refused_not_ignored(self) -> None:
        (self.root / 'own' / 'addon-1.0.jar').unlink()
        with self.assertRaises(MissingJarError) as caught:
            self.instance('client').install_mods()
        self.assertIn('build that project first', str(caught.exception))

    def test_overrides_are_copied_over_the_instance(self) -> None:
        self.instance('server').install_overrides()
        self.assertEqual((self.layout.server_dir / 'config' / 'a.toml').read_text(), 'x')

    def test_nothing_is_touched_while_the_instance_runs(self) -> None:
        def client_running() -> object:
            """Pretends the client game is open."""
            return [ProcessInfo(99, 'javaw.exe', 'javaw.exe --gameDir %s' % (self.layout.client_dir / 'mc'))]

        client = self.instance('client', client_running)
        for action in (client.install_mods, client.install_overrides, client.ensure_stopped):
            with self.assertRaises(InstanceRunningError) as caught:
                action()
            self.assertIn('99', str(caught.exception))
        self.assertFalse(
            (self.layout.client_game_dir / 'mods').exists(), 'a running client must not even get a mods folder'
        )
