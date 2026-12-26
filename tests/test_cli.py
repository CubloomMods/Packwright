import contextlib
import io
import json
from unittest import mock

from packwright.cli import main
from tests.features.pack.pack_fixture import PackFixture, fake_file, fake_project

READ_URL = 'packwright.integrations.curseforge.curse_forge_projects.read_url'


class CliTests(PackFixture):
    """Class Cli behaves correctly"""

    def test_main_resolve_with_a_failing_mod_resolves_the_rest_and_returns_1(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        offline = mock.patch(
            'packwright.integrations.curseforge.curse_forge_projects.read_url', side_effect=OSError('offline')
        )
        with offline, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(['-C', self.root, 'resolve', 'missing', 'alpha'])
        self.assertEqual(code, 1)
        self.assertIn('alpha-new.jar', out.getvalue())
        self.assertIn('missing', err.getvalue())

    def test_main_refresh_reaches_resolve_and_lock(self) -> None:
        self.put('pack/mods.txt', 'alpha core\n')
        answer = json.dumps(fake_project(10, 'Alpha', [fake_file(7, 'new.jar', '2027-01-01')])).encode()
        for command in (['resolve', '--refresh', 'alpha'], ['lock', '--refresh']):
            with mock.patch(READ_URL, return_value=answer) as read_url, contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(['-C', self.root, *command]), 0)
            read_url.assert_called_once()

    def test_main_update_prints_the_command_that_reinstalls(self) -> None:
        old, new, url = 'a' * 40, 'b' * 40, 'https://example.test/p'
        self.put('pyproject.toml', f'[dependency-groups]\nrun = ["packwright @ git+{url}@{old}"]\n')
        out = io.StringIO()
        remote = mock.patch.multiple(
            'packwright.integrations.git.GitRemote',
            head=mock.Mock(return_value=new),
            committed_at=mock.Mock(return_value=1),
        )
        with remote, contextlib.redirect_stdout(out):
            self.assertEqual(main(['-C', self.root, 'update']), 0)
        self.assertIn(f'pip install --force-reinstall --no-deps "packwright @ git+{url}@{new}"', out.getvalue())
