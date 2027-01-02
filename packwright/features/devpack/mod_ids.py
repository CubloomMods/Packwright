import tomllib
import zipfile
from pathlib import Path

from packwright.core.constants.devpack import MOD_METADATA


def mod_ids(jar: Path) -> frozenset[str]:
    """The ids of the mods inside a jar; empty for a jar that declares none or cannot be read."""
    try:
        with zipfile.ZipFile(jar) as archive:
            names = set(archive.namelist())
            for file in MOD_METADATA:
                if file in names:
                    data = tomllib.loads(archive.read(file).decode('utf-8'))
                    return frozenset(str(mod['modId']) for mod in data.get('mods', []) if 'modId' in mod)
    except OSError, zipfile.BadZipFile, ValueError:
        return frozenset()
    return frozenset()
