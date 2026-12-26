"""Isolated Minecraft test instances (a dedicated server and a client) for a modpack repository.

Reusable across packs: describe your layout with `InstanceLayout` and the classes do the rest.
The one rule everything here enforces: never touch an instance whose game process is running (it may hold a world someone is playing in).
"""

import glob
import json
import os
import shutil
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path


class InstanceRunningError(RuntimeError):
    """A game process is using the instance. Ask the person to close it; never kill it."""


class MissingJarError(FileNotFoundError):
    """A locked mod jar is not in the local cache, or one of the pack's own jars has not been built."""


class AmbiguousJarError(ValueError):
    """A pattern for one of the pack's own jars matches several files, so two versions of a mod would be installed."""


@dataclass(frozen=True)
class ProcessInfo:
    """A running process."""

    pid: int
    name: str
    command_line: str


def list_processes() -> list:
    """All running processes (Windows via PowerShell, elsewhere via ps)."""
    if os.name == 'nt':
        script = 'Get-CimInstance Win32_Process | Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress'
        out = subprocess.run(
            ['powershell', '-NoProfile', '-Command', script], capture_output=True, text=True, check=True
        ).stdout
        return parse_process_json(out)
    out = subprocess.run(['ps', '-eo', 'pid=,comm=,args='], capture_output=True, text=True, check=True).stdout
    found = []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) >= 2 and parts[0].isdigit():
            found.append(ProcessInfo(int(parts[0]), parts[1], parts[2] if len(parts) > 2 else ''))
    return found


def parse_process_json(text: str) -> list:
    """Read the process list PowerShell prints."""
    data = json.loads(text) if text.strip() else []
    if isinstance(data, dict):
        data = [data]
    return [ProcessInfo(int(p['ProcessId']), p.get('Name') or '', p.get('CommandLine') or '') for p in data]


def _normal(path_text: object) -> str:
    return str(path_text).replace('\\', '/').lower()


def java_processes_in(directory: Path, processes: list) -> list:
    """Java processes whose command line mentions `directory` (the instance's folder)."""
    where = _normal(Path(directory).resolve())
    return [p for p in processes if p.name.lower().startswith('java') and where in _normal(p.command_line)]


def dedicated_servers(processes: list) -> list:
    """A dedicated NeoForge server is started with relative arguments, so its folder never appears in the command line.
    Be conservative: any java process running `nogui` with NeoForge counts, whichever folder it belongs to."""
    return [
        p
        for p in processes
        if p.name.lower().startswith('java') and 'nogui' in p.command_line and 'neoforged' in p.command_line.lower()
    ]


@dataclass(frozen=True)
class InstanceLayout:
    """The folders and files of the test instances."""

    root: Path
    lock_file: Path
    jar_cache: Path
    overrides: Path
    server_dir: Path
    client_dir: Path  # the folder holding the launcher's `mc` game directory
    client_game_dir: Path
    own_jar_patterns: tuple = ()  # globs relative to root: jars built by the pack's own add-ons
    loader_version: str = ''

    def own_jars(self) -> list:
        """One jar per pattern: none means it was not built, several would install a mod twice."""
        jars = []
        for pattern in self.own_jar_patterns:
            found = sorted(glob.glob(str(self.root / pattern)))
            if not found:
                raise MissingJarError('no jar matches %s: build that project first' % pattern)
            if len(found) > 1:
                raise AmbiguousJarError(
                    '%s matches %d jars (%s): name the exact file'
                    % (pattern, len(found), ', '.join(Path(f).name for f in found))
                )
            jars.append(Path(found[0]))
        return jars


class TestInstance:
    """One isolated server or client folder."""

    __test__ = False  # not a unittest case

    def __init__(self, layout: InstanceLayout, directory: Path, side: str, lister: Callable = list_processes) -> None:
        self.layout, self.directory, self.side, self._list = layout, Path(directory), side, lister

    @property
    def mods_dir(self) -> Path:
        """Where this instance's mods go."""
        return (self.layout.client_game_dir if self.side == 'client' else self.layout.server_dir) / 'mods'

    def running(self) -> list:
        """The processes using this instance."""
        processes = self._list()
        return dedicated_servers(processes) if self.side == 'server' else java_processes_in(self.directory, processes)

    def ensure_stopped(self) -> None:
        """Raise if the instance is running."""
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

    def install_overrides(self) -> None:
        """Copy the pack's configs, scripts and quests over the instance."""
        self.ensure_stopped()
        target = self.layout.client_game_dir if self.side == 'client' else self.layout.server_dir
        shutil.copytree(self.layout.overrides, target, dirs_exist_ok=True)


def parse_commands(text: str) -> list:
    """Command file: one `<seconds to wait> <console command>` per line; blank lines and `#` comments are ignored."""
    commands = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        delay, _, command = line.partition(' ')
        try:
            commands.append((float(delay), command.strip()))
        except ValueError:
            raise ValueError('command file line %d: expected "<seconds> <command>", got %r' % (number, line)) from None
        if not command.strip():
            raise ValueError('command file line %d has no command' % number)
    return commands


@dataclass
class ServerRunner:
    """Starts the dedicated server, types the scripted console commands, then stops it. Only ever stops the process it started."""

    instance: TestInstance
    java_command: list = field(default_factory=list)
    stop_delay: float = 5.0
    shutdown_timeout: float = 300.0

    @classmethod
    def for_neoforge(cls, instance: TestInstance, loader_version: str) -> ServerRunner:
        """A runner for a NeoForge server."""
        args = 'win_args.txt' if os.name == 'nt' else 'unix_args.txt'
        return cls(
            instance,
            ['java', '@user_jvm_args.txt', '@libraries/net/neoforged/neoforge/%s/%s' % (loader_version, args), 'nogui'],
        )

    def run(self, commands: list[tuple[float, str]], log_path: Path) -> int:
        """Run the server, send the commands and stop it."""
        self.instance.ensure_stopped()
        server_dir = self.instance.layout.server_dir
        with open(log_path, 'w', encoding='utf-8') as log:
            process = subprocess.Popen(
                self.java_command,
                cwd=server_dir,
                stdin=subprocess.PIPE,
                stdout=log,
                stderr=subprocess.STDOUT,
                text=True,
            )
            try:
                for delay, command in commands:
                    time.sleep(delay)
                    self._send(process, command)
                time.sleep(self.stop_delay)
                self._send(process, 'stop')
                assert process.stdin is not None
                process.stdin.close()
                return process.wait(timeout=self.shutdown_timeout)
            except subprocess.TimeoutExpired, BrokenPipeError:
                process.kill()
                raise
            finally:
                if process.poll() is None:
                    process.kill()

    @staticmethod
    def _send(process: subprocess.Popen, command: str) -> None:
        assert process.stdin is not None
        process.stdin.write(command + '\n')
        process.stdin.flush()
