"""`packwright play <flavour>`: makes a flavour's game folder from its one file and opens the game."""

import glob
import json
import shutil
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

from packwright.core.constants import devpack as names
from packwright.core.errors import MissingJarError
from packwright.features.devpack.devpack import Devpack
from packwright.features.devpack.flavour import Flavour
from packwright.features.devpack.mod_ids import mod_ids
from packwright.features.devpack.project_builder import ProjectBuilder
from packwright.features.pack.fetch import fetch_all
from packwright.features.pack.lock import read_lock
from packwright.features.pack.lock_builder import LockBuilder
from packwright.features.pack.ports import JarDownloader, ModRepository
from packwright.features.testing.instance import GameInstance, InstanceLayout
from packwright.find_launcher import find_launcher
from packwright.integrations.curseforge.curse_forge_downloads import CurseForgeDownloads
from packwright.integrations.curseforge.curse_forge_projects import CurseForgeProjects
from packwright.pack_build import run_build
from packwright.play import launch_command
from packwright.shared.pack_config import PackConfig


class FlavourRun:
    """One flavour of a devpack, from its file to a running game."""

    def __init__(
        self,
        devpack: Devpack,
        flavour: Flavour,
        repository: Callable[[PackConfig, bool], ModRepository] | None = None,
        downloader: JarDownloader | None = None,
        builder: ProjectBuilder | None = None,
        build_pack: Callable[[PackConfig], int] = run_build,
    ) -> None:
        """`repository`, `downloader`, `builder` and `build_pack` reach outside; tests pass fakes."""
        self.devpack, self.flavour = devpack, flavour
        self.repository = repository or _curseforge
        self.downloader = downloader or CurseForgeDownloads()
        self.builder = builder or ProjectBuilder()
        self.build_pack = build_pack
        self.pack = PackConfig.load(flavour.pack) if flavour.pack else None
        self.folder = devpack.root / names.RUN / flavour.name
        self.config = PackConfig(
            str(devpack.root),
            flavour.name,
            flavour.name,
            '0',
            minecraft=self.pack.minecraft if self.pack else devpack.minecraft,
            loader_version=self.pack.loader_version if self.pack else devpack.loader_version,
            mod_list=f'{names.RUN}/{flavour.name}/mods.txt',
            lock_file=f'{names.RUN}/{flavour.name}/picked.lock.json',
            cache=names.CACHE,
        )

    def layout(self, jars: Sequence[Path] = ()) -> InstanceLayout:
        """The flavour's own game folder, with these jars added to its locked mods."""
        return InstanceLayout(
            root=self.devpack.root,
            lock_file=self.folder / 'mods.lock.json',
            jar_cache=self.devpack.root / names.CACHE / 'jars',
            overrides=self.folder / 'none',
            server_dir=self.folder / 'server',
            client_dir=self.folder,
            client_game_dir=self.folder / 'mc',
            own_jar_patterns=tuple(glob.escape(str(jar)) for jar in jars),
            loader_version=self.config.loader_version,
        )

    def prepare(self, extra: Sequence[str] = (), refresh: bool = False, client: GameInstance | None = None) -> int:
        """Builds, downloads and fills the game folder. `extra` names more projects. Returns how many mods are in.

        Refuses while this flavour's game runs. Raises when a build or a download fails.
        """
        client = client or GameInstance(self.layout(), self.folder, 'client')
        client.ensure_stopped()
        projects = [self.devpack.project(name) for name in dict.fromkeys((*self.flavour.projects, *extra))]
        if self.pack:
            self.build_pack(self.pack)
        built = [self.builder.build(project) for project in projects]
        self._lock(refresh)
        client.layout = self.layout((*self._pack_jars(), *built))
        client.install_mods()
        self._drop_older_copies(client.mods_dir, built)
        overrides = [self.pack.path(self.pack.overrides)] if self.pack else []
        client.install_overrides([*overrides, *self.flavour.overrides])
        return len(list(client.mods_dir.glob('*.jar')))

    def _lock(self, refresh: bool) -> None:
        """Picks versions when the list changed or `refresh`, adds the modpack's, and downloads what is missing."""
        wanted = f'# Minecraft {self.config.minecraft}\n' + ''.join(
            ' '.join((mod.partition('@')[0], names.MOD_CATEGORY, mod.partition('@')[2])).strip() + '\n'
            for mod in self.flavour.mods
        )
        mod_list = self.config.path(self.config.mod_list)
        picked = self.config.path(self.config.lock_file)
        known = mod_list.read_text(encoding='utf-8') if mod_list.is_file() else None
        if refresh or known != wanted or not picked.is_file():
            picked.unlink(missing_ok=True)
            mod_list.parent.mkdir(parents=True, exist_ok=True)
            mod_list.write_text(wanted, encoding='utf-8', newline='\n')
            LockBuilder(self.config, self.repository(self.config, refresh)).write()
        rows = read_lock(self.config)
        if self.pack:
            own = {row.project_id for row in rows}
            rows = [row for row in read_lock(self.pack) if row.project_id not in own] + rows
            self._reuse_downloads()
        merged = self.folder / 'mods.lock.json'
        merged.write_text(json.dumps([row.to_json() for row in rows], indent=1), encoding='utf-8', newline='\n')
        failed = fetch_all(
            PackConfig(
                self.config.root,
                self.config.name,
                self.config.slug,
                '0',
                lock_file=f'{names.RUN}/{self.flavour.name}/mods.lock.json',
                cache=names.CACHE,
            ),
            self.downloader,
        )
        if failed:
            raise MissingJarError(f'{failed} mod(s) could not be downloaded; run again')

    def _reuse_downloads(self) -> None:
        """Copies the jars the modpack already downloaded, so they are not fetched twice."""
        assert self.pack is not None
        target = self.devpack.root / names.CACHE / 'jars'
        target.mkdir(parents=True, exist_ok=True)
        for jar in (self.pack.path(self.pack.cache) / 'jars').glob('*.jar'):
            if not (target / jar.name).exists():
                shutil.copy(jar, target / jar.name)

    def _pack_jars(self) -> list[Path]:
        """The jars the modpack builds itself, as they are on disk now."""
        if not self.pack:
            return []
        return [
            Path(found) for pattern in self.pack.own_mods for found in sorted(glob.glob(str(self.pack.path(pattern))))
        ]

    def _drop_older_copies(self, mods: Path, built: Sequence[Path]) -> None:
        """Removes any other jar of a mod that was just built, as the game refuses two."""
        fresh = {jar.name for jar in built}
        ids = {mod for jar in built for mod in mod_ids(jar)}
        for jar in mods.glob('*.jar'):
            if jar.name not in fresh and mod_ids(jar) & ids:
                jar.unlink()


def _curseforge(config: PackConfig, refresh: bool) -> ModRepository:
    """The CurseForge lookup for a flavour."""
    return CurseForgeProjects(config.path(config.cache), config.minecraft, config.loader_label, refresh=refresh)


def run_devpack(
    start: str,
    name: str | None = None,
    extra: Sequence[str] = (),
    refresh: bool = False,
    call: Callable[..., int] = subprocess.call,
    find: Callable[[], list[str]] = find_launcher,
) -> int:
    """Prepares the flavour, or the default one, and opens the game. Returns the game's exit code."""
    devpack = Devpack.load(Devpack.find(start))
    run = FlavourRun(devpack, devpack.named(name))
    # Looked up before anything changes, so a missing launcher costs nothing.
    launcher = find()
    print('client mods', run.prepare(extra, refresh), flush=True)
    command = launch_command(
        launcher, run.config.loader_version, str(devpack.root / names.CACHE / 'minecraft'), str(run.folder / 'mc')
    )
    return call(command, cwd=run.folder)


def build_devpack(start: str, builder: ProjectBuilder | None = None) -> int:
    """Builds your own mods that the default flavour holds, and says where each jar is."""
    devpack = Devpack.load(Devpack.find(start))
    projects = [devpack.project(name) for name in devpack.named(None).projects]
    builder = builder or ProjectBuilder()
    for project in projects:
        print('built', builder.build(project), flush=True)
    return 0
