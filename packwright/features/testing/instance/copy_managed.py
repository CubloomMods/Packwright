import json
import shutil
from collections.abc import Sequence
from pathlib import Path

from packwright.core.constants.testing import COPIED_RECORD


def copy_managed(sources: Sequence[Path], target: Path) -> None:
    """Copies the source folders into `target`, the last one winning, and removes what an earlier copy left there.

    Only files this function copied are removed, so worlds, options and other files of the game stay.
    """
    files = {
        file.relative_to(source).as_posix(): file for source in sources for file in source.rglob('*') if file.is_file()
    }
    record = target / COPIED_RECORD
    for relative in sorted(set(_recorded(record)) - set(files)):
        _remove(target, relative)
    for source in sources:
        shutil.copytree(source, target, dirs_exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    record.write_text(json.dumps(sorted(files), indent=1), encoding='utf-8', newline='\n')


def _recorded(record: Path) -> list[str]:
    """The files of the last copy; none when there was none or its record cannot be read."""
    try:
        names = json.loads(record.read_text(encoding='utf-8'))
    except OSError, ValueError:
        return []
    return [name for name in names if isinstance(name, str)] if isinstance(names, list) else []


def _remove(target: Path, relative: str) -> None:
    """Deletes one copied file and the folders it leaves empty, never anything outside `target`."""
    file = (target / relative).resolve()
    if not file.is_relative_to(target.resolve()) or not file.is_file():
        return
    file.unlink()
    folder = file.parent
    while folder != target.resolve() and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent
