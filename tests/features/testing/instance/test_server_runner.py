import sys
import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import InstanceRunningError
from packwright.features.testing.instance import (
    GameInstance,
    ProcessInfo,
    ServerRunner,
)
from tests.features.testing.instance.fixtures import make_layout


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
                GameInstance(layout, layout.server_dir, 'server', lambda: []),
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
                """Pretends a server is already running."""
                return [ProcessInfo(7, 'java.exe', 'java.exe nogui net.neoforged')]

            runner = ServerRunner(GameInstance(layout, layout.server_dir, 'server', busy), ['never-run'])
            with self.assertRaises(InstanceRunningError):
                runner.run([], Path(tmp) / 'x.log')
            self.assertFalse((Path(tmp) / 'x.log').exists())
