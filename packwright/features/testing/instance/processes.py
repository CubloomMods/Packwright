import json
import os
import subprocess
from pathlib import Path

from packwright.features.testing.instance.process_info import ProcessInfo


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
    """Turns the process list printed by PowerShell into objects."""
    data = json.loads(text) if text.strip() else []
    if isinstance(data, dict):
        data = [data]
    return [ProcessInfo(int(p['ProcessId']), p.get('Name') or '', p.get('CommandLine') or '') for p in data]


def _normal(path_text: object) -> str:
    """Writes a path one way (forward slashes, lower case) so the same folder written two ways compares equal."""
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
