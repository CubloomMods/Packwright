import json
import shutil
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from packwright.core.errors import InstanceRunningError, MissingJarError

if TYPE_CHECKING:
    from packwright.features.testing.instance.instance_layout import InstanceLayout
from packwright.features.testing.instance.copy_managed import copy_managed
from packwright.features.testing.instance.processes import dedicated_servers, java_processes_in, list_processes


class GameInstance:
    """One test server or client folder that is separate from your own Minecraft."""

    __test__ = False  # not a unittest case

    def __init__(self, layout: InstanceLayout, directory: Path, side: str, lister: Callable = list_processes) -> None:
        """`lister` reports the running processes; tests pass a fake one."""
        self.layout, self.directory, self.side, self._list = layout, Path(directory), side, lister

    @property
    def mods_dir(self) -> Path:
        """The folder the mod jars are copied into."""
        return (self.layout.client_game_dir if self.side == 'client' else self.layout.server_dir) / 'mods'

    def running(self) -> list:
        """The game processes currently using this folder."""
        processes = self._list()
        return dedicated_servers(processes) if self.side == 'server' else java_processes_in(self.directory, processes)

    def ensure_stopped(self) -> None:
        """Raises if a game is using this folder, so files are never changed under it."""
        found = self.running()
        if found:
            raise InstanceRunningError(
                'the %s instance is running (pid %s). Close it first; it may hold a world in use.'
                % (self.side, ', '.join(str(p.pid) for p in found))
            )

    def install_mods(self) -> int:
        """Replace the instance's mods with the locked set (server skips client-only mods) plus the pack's own jars."""
        self.ensure_stopped()
        self.mods_dir.mkdir(parents=True, exist_ok=True)
        for old in self.mods_dir.glob('*.jar'):
            old.unlink()
        for mod in json.loads(self.layout.lock_file.read_text(encoding='utf-8')):
            if self.side == 'server' and mod['sides'] == ['Client']:
                continue
            cached = self.layout.jar_cache / ('%s-%s' % (mod['fileID'], mod['file']))
            if not cached.is_file():
                raise MissingJarError('%s is not cached; run `packwright fetch`' % cached.name)
            shutil.copy(cached, self.mods_dir / mod['file'])
        for jar in self.layout.own_jars():
            shutil.copy(jar, self.mods_dir / jar.name)
        return len(list(self.mods_dir.glob('*.jar')))

    def install_overrides(self, sources: Sequence[Path] | None = None) -> None:
        """Copy the pack's configs, scripts and quests over the instance."""
        self.ensure_stopped()
        target = self.layout.client_game_dir if self.side == 'client' else self.layout.server_dir
        copy_managed(sources if sources is not None else [self.layout.overrides], target)
