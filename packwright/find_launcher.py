"""Finds portablemc, which starts the game."""

import os
import shutil
import subprocess
from collections.abc import Callable

from packwright.core.errors import PackwrightError


def has_portablemc(python: str) -> bool:
    """True when this Python can import portablemc."""
    return subprocess.run([python, '-c', 'import portablemc'], capture_output=True, check=False).returncode == 0


def find_launcher(
    path: str | None = None,
    which: Callable[..., str | None] = shutil.which,
    has: Callable[[str], bool] = has_portablemc,
) -> list[str]:
    """The start of the launch command: the portablemc script, or a Python on PATH that has the module.

    In an activated environment the first `python` is the environment's own, which usually lacks portablemc, so every
    folder of PATH is tried. Raises PackwrightError when none has it.
    """
    path = os.environ.get('PATH', '') if path is None else path
    script = which('portablemc', path=path)
    if script:
        return [script]
    for folder in path.split(os.pathsep):
        python = folder and which('python', path=folder)
        if python and has(python):
            return [python, '-m', 'portablemc']
    raise PackwrightError('portablemc was not found; install it with `python -m pip install portablemc`')
