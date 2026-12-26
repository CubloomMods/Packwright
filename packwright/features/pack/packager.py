"""Builds the CurseForge ZIP: manifest.json, modlist.html and overrides/. Third-party jars are never included."""

import glob
import json
import os
import zipfile
from pathlib import Path

from packwright.core.errors import MissingJarError, PackCheckError
from packwright.features.pack.check import run_checks
from packwright.features.pack.lock import read_lock
from packwright.features.pack.lock_entry import LockEntry
from packwright.shared.pack_config import PackConfig


class Packager:
    """Builds the ZIP a player imports into CurseForge.

    It lists the mods by id, so no one else's jar is copied into it.
    """

    def __init__(self, config: PackConfig) -> None:
        """Takes the pack to package."""
        self.config = config

    def manifest(self, lock: list[LockEntry]) -> dict[str, object]:
        """The file list CurseForge reads to download the mods on import."""
        c = self.config
        return {
            'minecraft': {
                'version': c.minecraft,
                'modLoaders': [{'id': f'{c.loader.lower()}-{c.loader_version}', 'primary': True}],
            },
            'manifestType': 'minecraftModpack',
            'manifestVersion': 1,
            'name': c.name,
            'version': c.version,
            'author': c.author,
            'projectID': c.project_id,
            'files': [{'projectID': r.project_id, 'fileID': r.file_id, 'required': True} for r in lock],
            'overrides': 'overrides',
        }

    @staticmethod
    def modlist_html(lock: list[LockEntry]) -> str:
        """The clickable mod list shown on the pack's CurseForge page."""
        items = '\n'.join(
            f'<li><a href="https://www.curseforge.com/projects/{r.project_id}">{r.title} ({r.file})</a></li>'
            for r in lock
        )
        return '<ul>\n' + items + '\n</ul>\n'

    def own_mod_jars(self, allow_missing: bool = False) -> list[str]:
        """Jars you build yourself, listed as glob patterns in packwright.json `ownMods`."""
        found: list[str] = []
        for pattern in self.config.own_mods:
            matches = sorted(glob.glob(str(self.config.path(pattern))))
            if not matches and not allow_missing:
                raise MissingJarError(f"ownMods pattern '{pattern}' matched no file (build the mod first)")
            found += matches
        return found

    def override_files(self) -> list[tuple[Path, str]]:
        """Each file of the overrides with its name in the ZIP."""
        base = self.config.path(self.config.overrides)
        out = [(path, 'overrides/' + path.relative_to(base).as_posix()) for path in base.rglob('*') if path.is_file()]
        return sorted(out, key=lambda pair: pair[1])

    def build(self, allow_missing_own_mods: bool = False) -> str:
        """Writes the ZIP, replacing an older one of the same version, and returns its path.

        Raises if `check` finds a problem, or if one of your own jars is not built and that is not allowed.
        """
        c = self.config
        problems = run_checks(c)
        if problems:
            raise PackCheckError('not packaged:\n' + '\n'.join(problems))
        lock = read_lock(c)
        jars = self.own_mod_jars(allow_missing_own_mods)
        c.path(c.dist).mkdir(parents=True, exist_ok=True)
        out = c.path(c.dist) / f'{c.slug}-{c.version}.zip'
        out.unlink(missing_ok=True)
        files = self.override_files() + [(Path(jar), 'overrides/mods/' + os.path.basename(jar)) for jar in jars]
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('manifest.json', json.dumps(self.manifest(lock), indent=2))
            archive.writestr('modlist.html', self.modlist_html(lock))
            for full, name in files:
                archive.write(full, name)
        print(f'{out}  mods {len(lock)}  override files {len(files)}  own jars {len(jars)}  bytes {out.stat().st_size}')
        return str(out)
