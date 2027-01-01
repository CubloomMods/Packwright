import tempfile
import unittest
from unittest import mock

from packwright.core.errors import InstanceRunningError
from packwright.play import launch_command, run_play
from packwright.shared.pack_config import PackConfig


class PlayTests(unittest.TestCase):
    """Class Play behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = scratch.name
        with open(f'{self.root}/packwright.json', 'w', encoding='utf-8') as file:
            file.write('{"name": "p", "slug": "p", "version": "1", "loaderVersion": "21.1.1"}')
        self.config = PackConfig.load(self.root)

    def test_builds_then_copies_then_opens_the_game(self) -> None:
        steps = mock.Mock()
        steps.client.install_mods.return_value = 3
        steps.call.return_value = 0
        self.assertEqual(run_play(self.config, steps.client, steps.build, steps.call), 0)
        order = [name for name, _, _ in steps.mock_calls]
        wanted = ['client.ensure_stopped', 'build', 'client.install_mods', 'client.install_overrides', 'call']
        self.assertEqual(order, wanted)

    def test_returns_the_games_exit_code_from_the_client_folder(self) -> None:
        steps = mock.Mock()
        steps.client.install_mods.return_value = 0
        steps.call.return_value = 7
        self.assertEqual(run_play(self.config, steps.client, steps.build, steps.call), 7)
        self.assertEqual(steps.call.call_args.kwargs['cwd'].parts[-2:], ('test', 'client'))
        steps.build.assert_called_once_with(self.config)

    def test_a_running_game_stops_it_before_anything_changes(self) -> None:
        steps = mock.Mock()
        steps.client.ensure_stopped.side_effect = InstanceRunningError('running')
        with self.assertRaises(InstanceRunningError):
            run_play(self.config, steps.client, steps.build, steps.call)
        steps.build.assert_not_called()
        steps.call.assert_not_called()

    def test_the_game_is_started_with_the_packs_loader(self) -> None:
        command = launch_command('21.1.1', {'portablemc': 'pmc'}.get)
        wanted = ['pmc', '--main-dir', 'main', 'start', 'neoforge::21.1.1', '--mc-dir', 'mc']
        self.assertEqual(command, [*wanted, '--username', 'DevTester', '--jvm-arg=-Xmx6G'])

    def test_without_a_launcher_script_it_runs_through_python(self) -> None:
        command = launch_command('21.1.1', {'python': 'py'}.get)
        self.assertEqual(command[:3], ['py', '-m', 'portablemc'])


if __name__ == '__main__':
    unittest.main()
