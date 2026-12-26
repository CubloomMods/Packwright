import json
import time
from pathlib import Path

from packwright.core.constants.curseforge import LOOKUP_HOST
from packwright.core.errors import NoCompatibleFileError
from packwright.integrations.curseforge.web import read_url


class CurseForgeProjects:
    """Finds which file of a mod the pack should use.

    Asks CFWidget, a free copy of CurseForge's data, and saves each answer in cache/cf/.
    """

    def __init__(self, cache_dir: str | Path, minecraft: str, loader_label: str, delay: float = 0.7) -> None:
        """Cache under `cache_dir/cf` and only offer files for this version and loader."""
        self.dir = Path(cache_dir) / 'cf'
        self.minecraft = minecraft
        self.loader_label = loader_label
        self.delay = delay
        self.dir.mkdir(parents=True, exist_ok=True)

    def info(self, slug_or_id: str) -> dict:
        """What CurseForge knows about a mod, including its files.

        The saved answer is reused for ever, so delete it to see newer releases.
        """
        path = self.dir / f'{slug_or_id}.json'
        if not path.exists():
            target = slug_or_id if slug_or_id.isdigit() else 'minecraft/mc-mods/' + slug_or_id
            path.write_bytes(read_url(LOOKUP_HOST + target, 30))
            time.sleep(self.delay)
        return json.loads(path.read_text(encoding='utf-8'))

    def compatible_files(self, info: dict) -> list[dict]:
        """Files built for this Minecraft version and loader, newest upload first."""
        files = [
            f for f in info.get('files', []) if self.minecraft in f['versions'] and self.loader_label in f['versions']
        ]
        return sorted(files, key=lambda f: f['uploaded_at'], reverse=True)

    def pick(self, info: dict, pin: int | None = None) -> dict:
        """The newest file for this Minecraft version and loader, or the pinned one.

        Raises if there is none.
        """
        files = self.compatible_files(info)
        title = info.get('title', '?')
        if not files:
            raise NoCompatibleFileError(f'{title}: no {self.minecraft} {self.loader_label} file')
        if pin is None:
            return files[0]
        for f in files:
            if f['id'] == pin:
                return f
        raise NoCompatibleFileError(f'{title}: pinned file {pin} is not a {self.minecraft} {self.loader_label} file')
