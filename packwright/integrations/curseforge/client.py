"""CurseForge lookups through the public CFWidget API (no API key), and downloads from its file host."""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from packwright.core.constants.curseforge import FILE_HOST, LOOKUP_HOST, USER_AGENT
from packwright.core.errors.errors import NoCompatibleFileError


def _read(url: str, timeout: int) -> bytes:
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


class CurseForge:
    """Project lookups, cached on disk."""

    def __init__(self, cache_dir: str | Path, minecraft: str, loader_label: str, delay: float = 0.7) -> None:
        """Cache under `cache_dir/cf` and only offer files for this version and loader."""
        self.dir = Path(cache_dir) / 'cf'
        self.minecraft = minecraft
        self.loader_label = loader_label
        self.delay = delay
        self.dir.mkdir(parents=True, exist_ok=True)

    def info(self, slug_or_id: str) -> dict:
        """Project data, cached as cache/cf/<slug>.json."""
        path = self.dir / f'{slug_or_id}.json'
        if not path.exists():
            target = slug_or_id if slug_or_id.isdigit() else 'minecraft/mc-mods/' + slug_or_id
            path.write_bytes(_read(LOOKUP_HOST + target, 30))
            time.sleep(self.delay)
        return json.loads(path.read_text(encoding='utf-8'))

    def compatible_files(self, info: dict) -> list[dict]:
        """Files built for this Minecraft version and loader, newest upload first."""
        files = [
            f for f in info.get('files', []) if self.minecraft in f['versions'] and self.loader_label in f['versions']
        ]
        return sorted(files, key=lambda f: f['uploaded_at'], reverse=True)

    def pick(self, info: dict, pin: int | None = None) -> dict:
        """The newest compatible file, or the pinned one."""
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


class CurseForgeFiles:
    """Downloads from CurseForge's file host."""

    def download(self, file_id: int, name: str) -> bytes:
        """The content of one file."""
        return _read(f'{FILE_HOST}/{file_id // 1000}/{file_id % 1000}/{urllib.parse.quote(name)}', 120)
