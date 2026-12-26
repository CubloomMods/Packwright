import contextlib
import io
from unittest import mock

from packwright.cli import main
from tests.features.pack.pack_fixture import PackFixture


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
