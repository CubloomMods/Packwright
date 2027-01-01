"""`packwright play`: builds the pack, copies it into the test client and opens the game."""

import shutil
import subprocess
import sys
from collections.abc import Callable

from packwright.features.testing.cli import pack_layout
from packwright.features.testing.instance import GameInstance
from packwright.pack_build import run_build
from packwright.shared.pack_config import PackConfig

PLAYER = 'DevTester'
MEMORY = '-Xmx6G'


def launch_command(loader_version: str, which: Callable[[str], str | None] = shutil.which) -> list[str]:
    """Starts the game with portablemc, from the test client's folder.

    portablemc is often installed for the system's Python and not in the pack's environment.
    """
    launcher = which('portablemc')
    start = [launcher] if launcher else [which('python') or sys.executable, '-m', 'portablemc']
    return [
        *start,
        '--main-dir',
        'main',
        'start',
        f'neoforge::{loader_version}',
        '--mc-dir',
        'mc',
        '--username',
        PLAYER,
        f'--jvm-arg={MEMORY}',
    ]


def run_play(
    config: PackConfig,
    client: GameInstance | None = None,
    build: Callable[[PackConfig], int] = run_build,
    call: Callable[..., int] = subprocess.call,
) -> int:
    """Refuses while the test client runs, so nothing changes under a game in use. Returns the game's exit code."""
    layout = pack_layout(config.root)
    client = client or GameInstance(layout, layout.client_dir, 'client')
    client.ensure_stopped()
    build(config)
    print('client mods', client.install_mods())
    client.install_overrides()
    layout.client_dir.mkdir(parents=True, exist_ok=True)
    return call(launch_command(layout.loader_version), cwd=layout.client_dir)
