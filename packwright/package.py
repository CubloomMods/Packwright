"""Builds the CurseForge ZIP: manifest.json + modlist.html + overrides/. Third-party jars are never included."""

import glob
import json
import os
import zipfile

from .config import PackConfig
from .lock import read_lock


class Packager:
    def __init__(self, config: PackConfig):
        self.config = config

    def manifest(self, lock: list) -> dict:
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
            'files': [{'projectID': r['projectID'], 'fileID': r['fileID'], 'required': True} for r in lock],
            'overrides': 'overrides',
        }

    @staticmethod
    def modlist_html(lock: list) -> str:
        items = '\n'.join(
            f'<li><a href="https://www.curseforge.com/projects/{r["projectID"]}">{r["title"]} ({r["file"]})</a></li>'
            for r in lock
        )
        return '<ul>\n' + items + '\n</ul>\n'

    def own_mod_jars(self, allow_missing: bool = False) -> list[str]:
        """Jars you build yourself (for example a companion mod). Listed as glob patterns in packwright.json `ownMods`."""
        found: list[str] = []
        for pattern in self.config.own_mods:
            matches = sorted(glob.glob(self.config.path(pattern)))
            if not matches and not allow_missing:
                raise FileNotFoundError(f"ownMods pattern '{pattern}' matched no file (build the mod first)")
            found += matches
        return found

    def override_files(self) -> list[tuple[str, str]]:
        base = self.config.path(self.config.overrides)
        out = []
        for root, _, files in os.walk(base):
            for name in files:
                full = os.path.join(root, name)
                out.append((full, 'overrides/' + os.path.relpath(full, base).replace('\\', '/')))
        return sorted(out, key=lambda t: t[1])

    def build(self, allow_missing_own_mods: bool = False) -> str:
        c = self.config
        lock = read_lock(c)
        jars = self.own_mod_jars(allow_missing_own_mods)
        os.makedirs(c.path(c.dist), exist_ok=True)
        out = c.path(os.path.join(c.dist, f'{c.slug}-{c.version}.zip'))
        if os.path.exists(out):
            os.remove(out)
        count = 0
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('manifest.json', json.dumps(self.manifest(lock), indent=2))
            z.writestr('modlist.html', self.modlist_html(lock))
            for full, arc in self.override_files():
                z.write(full, arc)
                count += 1
            for jar in jars:
                z.write(jar, 'overrides/mods/' + os.path.basename(jar))
                count += 1
        print(f'{out}  mods {len(lock)}  override files {count}  own jars {len(jars)}  bytes {os.path.getsize(out)}')
        return out
