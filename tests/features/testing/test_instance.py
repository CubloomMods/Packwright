import json
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from packwright.features.testing import instance as I
from packwright.features.testing.instance import (
    AmbiguousJarError,
    InstanceLayout,
    InstanceRunningError,
    MissingJarError,
    ProcessInfo,
    ServerRunner,
    TestInstance,
    parse_commands,
    parse_process_json,
)


class ProcessTests(unittest.TestCase):
    """Class Process behaves correctly"""

    CLIENT = ProcessInfo(
        10, 'javaw.exe', r'javaw.exe -cp x --gameDir C:\Projects\Pack\test\client\mc --username DevTester'
    )
    SERVER = ProcessInfo(
        11, 'java.exe', 'java.exe @user_jvm_args.txt @libraries/net/neoforged/neoforge/21.1.268/win_args.txt nogui'
    )
    OTHER = ProcessInfo(12, 'javaw.exe', r'javaw.exe --gameDir C:\Users\me\AppData\Roaming\.minecraft')
    NOTJAVA = ProcessInfo(13, 'notepad.exe', r'notepad.exe C:\Projects\Pack\test\client\notes.txt')

    def test_client_is_found_by_its_folder_regardless_of_slashes_and_case(self) -> None:
        folder = (
            Path(tempfile.gettempdir()).resolve() / 'Pack' / 'test' / 'client'
        )  # absolute on Windows and Linux alike
        for spelled in (str(folder).replace('/', '\\').upper(), str(folder).replace('\\', '/').lower()):
            client = ProcessInfo(10, 'javaw.exe', 'javaw.exe -cp x --gameDir %s --username DevTester' % spelled)
            found = I.java_processes_in(folder, [client, self.OTHER, self.NOTJAVA])
            self.assertEqual([p.pid for p in found], [10], spelled)

    def test_a_players_own_minecraft_is_never_matched(self) -> None:
        self.assertEqual(I.java_processes_in(Path('C:/Projects/Pack/test/client'), [self.OTHER]), [])

    def test_server_is_found_even_though_its_folder_is_not_on_the_command_line(self) -> None:
        self.assertEqual([p.pid for p in I.dedicated_servers([self.CLIENT, self.SERVER, self.OTHER])], [11])

    def test_parse_process_json_handles_one_many_and_none(self) -> None:
        one = json.dumps({'ProcessId': 5, 'Name': 'java.exe', 'CommandLine': None})
        self.assertEqual(parse_process_json(one), [ProcessInfo(5, 'java.exe', '')])
        self.assertEqual(
            len(parse_process_json(json.dumps([{'ProcessId': 1, 'Name': 'a', 'CommandLine': 'b'}] * 3))), 3
        )
        self.assertEqual(parse_process_json(''), [])

    def test_the_real_process_list_works_and_contains_this_python(self) -> None:
        names = {p.name.lower() for p in I.list_processes()}
        self.assertTrue(any(n.startswith('python') for n in names))


def make_layout(root: Path) -> object:
    (root / 'cache' / 'jars').mkdir(parents=True)
    (root / 'overrides' / 'config').mkdir(parents=True)
    (root / 'overrides' / 'config' / 'a.toml').write_text('x')
    (root / 'own').mkdir()
    (root / 'own' / 'addon-1.0.jar').write_text('own')
    lock = [
        {'fileID': 1, 'file': 'both.jar', 'sides': ['Client', 'Server']},
        {'fileID': 2, 'file': 'ui.jar', 'sides': ['Client']},
        {'fileID': 3, 'file': 'srv.jar', 'sides': ['Server']},
    ]
    (root / 'lock.json').write_text(json.dumps(lock))
    for m in lock:
        (root / 'cache' / 'jars' / ('%d-%s' % (m['fileID'], m['file']))).write_text('jar')
    return InstanceLayout(
        root=root,
        lock_file=root / 'lock.json',
        jar_cache=root / 'cache' / 'jars',
        overrides=root / 'overrides',
        server_dir=root / 'server',
        client_dir=root / 'client',
        client_game_dir=root / 'client' / 'mc',
        own_jar_patterns=('own/addon-*.jar',),
        loader_version='1',
    )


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
        directory = self.layout.server_dir if side == 'server' else self.layout.client_dir
        return TestInstance(self.layout, directory, side, lister or self.stopped)

    def names(self, folder: str) -> object:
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
            return [ProcessInfo(99, 'javaw.exe', 'javaw.exe --gameDir %s' % (self.layout.client_dir / 'mc'))]

        client = self.instance('client', client_running)
        for action in (client.install_mods, client.install_overrides, client.ensure_stopped):
            with self.assertRaises(InstanceRunningError) as caught:
                action()
            self.assertIn('99', str(caught.exception))
        self.assertFalse(
            (self.layout.client_game_dir / 'mods').exists(), 'a running client must not even get a mods folder'
        )


class CommandFileTests(unittest.TestCase):
    """Class CommandFile behaves correctly"""

    def test_parse_skips_blanks_and_comments(self) -> None:
        self.assertEqual(
            parse_commands('# boot\n\n45 projecte reloadEMC\n 2.5   say hi there \n'),
            [(45.0, 'projecte reloadEMC'), (2.5, 'say hi there')],
        )

    def test_bad_lines_are_reported_with_their_number(self) -> None:
        with self.assertRaisesRegex(ValueError, 'line 2'):
            parse_commands('1 ok\nreload\n')
        with self.assertRaisesRegex(ValueError, 'line 1'):
            parse_commands('5\n')


class ServerRunnerTests(unittest.TestCase):
    """Class ServerRunner behaves correctly"""

    def test_commands_are_typed_in_order_then_stop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            layout = make_layout(root)
            layout.server_dir.mkdir()
            fake_server = 'import sys\nfor line in sys.stdin:\n    print("GOT", line.strip(), flush=True)\n    if line.strip() == "stop": break\n'
            (root / 'fake.py').write_text(fake_server)
            runner = ServerRunner(
                TestInstance(layout, layout.server_dir, 'server', lambda: []),
                [sys.executable, str(root / 'fake.py')],
                stop_delay=0,
                shutdown_timeout=30,
            )
            code = runner.run([(0, 'list'), (0, 'say hi')], root / 'run.log')
            self.assertEqual(code, 0)
            self.assertEqual((root / 'run.log').read_text().split(), ['GOT', 'list', 'GOT', 'say', 'hi', 'GOT', 'stop'])

    def test_refuses_to_start_over_a_running_server(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            layout = make_layout(Path(tmp))

            def busy() -> object:
                return [ProcessInfo(7, 'java.exe', 'java.exe nogui net.neoforged')]

            runner = ServerRunner(TestInstance(layout, layout.server_dir, 'server', busy), ['never-run'])
            with self.assertRaises(InstanceRunningError):
                runner.run([], Path(tmp) / 'x.log')
            self.assertFalse((Path(tmp) / 'x.log').exists())


if __name__ == '__main__':
    unittest.main()
