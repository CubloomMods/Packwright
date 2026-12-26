"""CurseForge lookups through the public CFWidget API (no API key). Results are cached on disk."""

import json
import os
import time
import urllib.request

USER_AGENT = 'Packwright/0.1 (+https://github.com/CubloomMods/Packwright)'


class CurseForge:
    def __init__(self, cache_dir: str, minecraft: str, loader_label: str, delay: float = 0.7):
        self.dir = os.path.join(cache_dir, 'cf')
        self.minecraft = minecraft
        self.loader_label = loader_label
        self.delay = delay
        os.makedirs(self.dir, exist_ok=True)

    def info(self, slug_or_id: str) -> dict:
        """Project data (id, title, files...). Cached as cache/cf/<slug>.json."""
        path = os.path.join(self.dir, f'{slug_or_id}.json')
        if not os.path.exists(path):
            target = slug_or_id if slug_or_id.isdigit() else 'minecraft/mc-mods/' + slug_or_id
            req = urllib.request.Request('https://api.cfwidget.com/' + target, headers={'User-Agent': USER_AGENT})
            data = urllib.request.urlopen(req, timeout=30).read()
            with open(path, 'wb') as f:
                f.write(data)
            time.sleep(self.delay)
        return json.load(open(path, encoding='utf-8'))

    def compatible_files(self, info: dict) -> list:
        """Files built for this Minecraft version and loader, newest upload first."""
        files = [
            f for f in info.get('files', []) if self.minecraft in f['versions'] and self.loader_label in f['versions']
        ]
        return sorted(files, key=lambda f: f['uploaded_at'], reverse=True)

    def pick(self, info: dict, pin: int | None = None) -> dict:
        files = self.compatible_files(info)
        if not files:
            raise LookupError(f'{info.get("title", "?")}: no {self.minecraft} {self.loader_label} file')
        if pin is None:
            return files[0]
        for f in files:
            if f['id'] == pin:
                return f
        raise LookupError(
            f'{info.get("title", "?")}: pinned file {pin} is not a {self.minecraft} {self.loader_label} file'
        )
