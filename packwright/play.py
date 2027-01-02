"""`packwright play`: builds the pack, copies it into the test client and opens the game."""

import subprocess
from collections.abc import Callable

from packwright.features.testing.cli import pack_layout
from packwright.features.testing.instance import GameInstance
from packwright.find_launcher import find_launcher
from packwright.pack_build import run_build
from packwright.shared.pack_config import PackConfig

PLAYER = 'DevTester'
MEMORY = '-Xmx6G'


def launch_command(launcher: list[str], loader_version: str, main_dir: str = 'main', mc_dir: str = 'mc') -> list[str]:
    """Starts the game with portablemc, from the test client's folder."""
    return [
        *launcher,
        '--main-dir',
        main_dir,
        'start',
        f'neoforge::{loader_version}',
        '--mc-dir',
        mc_dir,
        '--username',
        PLAYER,
        f'--jvm-arg={MEMORY}',
    ]


def run_play(
    config: PackConfig,
    client: GameInstance | None = None,
    build: Callable[[PackConfig], int] = run_build,
    call: Callable[..., int] = subprocess.call,
    find: Callable[[], list[str]] = find_launcher,
) -> int:
    """Refuses while the test client runs, so nothing changes under a game in use. Returns the game's exit code."""
    layout = pack_layout(config.root)
    client = client or GameInstance(layout, layout.client_dir, 'client')
    client.ensure_stopped()
    # Looked up before anything changes, so a missing launcher costs nothing.
    launcher = find()
    build(config)
    print('client mods', client.install_mods())
    client.install_overrides()
    layout.client_dir.mkdir(parents=True, exist_ok=True)
    return call(launch_command(launcher, layout.loader_version), cwd=layout.client_dir)
