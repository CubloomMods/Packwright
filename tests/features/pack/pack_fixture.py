"""A small pack on disk, with cached CurseForgeProjects answers for two mods."""

import json
import os
import tempfile
import unittest
from pathlib import Path

from packwright.features.pack.lock_builder import LockBuilder
from packwright.integrations.curseforge import CurseForgeProjects
from packwright.shared.pack_config import PackConfig


def fake_project(pid: int, title: str, files: list) -> object:
    """What CurseForge would answer for one mod."""
    return {'id': pid, 'title': title, 'files': files}


def fake_file(
    fid: int,
    name: str,
    uploaded: str,
    versions: tuple = ('1.21.1', 'NeoForge', 'Client', 'Server'),
    type_: str = 'release',
) -> object:
    """One file of a fake mod, by default for NeoForge 1.21.1."""
    return {
        'id': fid,
        'name': name,
        'uploaded_at': uploaded,
        'versions': list(versions),
        'filesize': 123,
        'type': type_,
    }


class PackFixture(unittest.TestCase):
    """A small pack in a temporary folder, with saved answers for two mods so nothing is downloaded."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, 'pack/overrides/config'))
        os.makedirs(os.path.join(self.root, 'cache/cf'))
        Path(self.root, 'packwright.json').write_text(
            json.dumps(
                {
                    'name': 'Test Pack',
                    'slug': 'Test-Pack',
                    'version': '1.0',
                    'author': 'me',
                    'minecraft': '1.21.1',
                    'loader': 'neoforge',
                    'loaderVersion': '21.1.1',
                    'ownMods': ['build/own-*.jar'],
                }
            ),
            encoding='utf-8',
        )
        self.put('pack/overrides/config/a.toml', 'x=1')
        self.cache(
            'alpha',
            fake_project(
                10,
                'Alpha',
                [
                    fake_file(1, 'alpha-old.jar', '2025-01-01'),
                    fake_file(2, 'alpha-new.jar', '2026-01-01'),
                    fake_file(3, 'alpha-fabric.jar', '2027-01-01', versions=('1.21.1', 'Fabric')),
                    fake_file(4, 'alpha-1.20.jar', '2027-06-01', versions=('1.20.1', 'NeoForge')),
                ],
            ),
        )
        self.cache(
            'beta',
            fake_project(
                20, 'Beta', [fake_file(5, 'beta.jar', '2026-02-01', versions=('1.21.1', 'NeoForge', 'Client'))]
            ),
        )
        self.config = PackConfig.load(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def put(self, rel: str, text: str) -> None:
        """Writes a file into the pack."""
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        Path(path).write_bytes(text if isinstance(text, bytes) else text.encode())

    def cache(self, slug: str, data: dict) -> None:
        """Saves a fake CurseForge answer for a mod."""
        Path(self.root, 'cache/cf', f'{slug}.json').write_text(json.dumps(data), encoding='utf-8')

    def lock(self, mods_txt: str) -> object:
        """Writes the mod list and locks it."""
        self.put('pack/mods.txt', mods_txt)
        return LockBuilder(
            self.config, CurseForgeProjects(os.path.join(self.root, 'cache'), '1.21.1', 'NeoForge')
        ).write()
