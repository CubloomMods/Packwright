"""Turns the mod list into an exact, pinned lock file (project id + file id per mod)."""

import json
import os

from .config import PackConfig
from .curseforge import CurseForge
from .modlist import ModEntry, parse


class LockBuilder:
    def __init__(self, config: PackConfig, curseforge: CurseForge):
        self.config = config
        self.cf = curseforge

    def entries(self) -> list[ModEntry]:
        return parse(open(self.config.path(self.config.mod_list), encoding='utf-8').read())

    def build(self) -> list:
        rows = []
        for entry in self.entries():
            info = self.cf.info(entry.slug)
            f = self.cf.pick(info, entry.pin)
            rows.append(
                {
                    'slug': entry.slug,
                    'title': info['title'],
                    'projectID': info['id'],
                    'fileID': f['id'],
                    'file': f['name'],
                    'size': f['filesize'],
                    'type': f['type'],
                    'cat': entry.category,
                    'sides': [v for v in f['versions'] if v in ('Client', 'Server')],
                }
            )
        return rows

    def write(self) -> list:
        rows = self.build()
        path = self.config.path(self.config.lock_file)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(rows, f, indent=1)
        return rows


def read_lock(config: PackConfig) -> list:
    return json.load(open(config.path(config.lock_file), encoding='utf-8'))
