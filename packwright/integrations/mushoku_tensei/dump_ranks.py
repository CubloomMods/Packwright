"""Dumps the guild rank range and shape of every Mineshoku creature kind (`MonsterKind` in the pinned mod jar) into data/mob_ranks.json:
{entity id: {"min": "E", "max": "E", "shape": "DRAGON"}}.

It reads the constructor calls in the enum's static initialiser with `javap` (a JDK is needed to refresh the dump, not to use it). Mineshoku
rolls each creature's rank between `min` and `max`, and what drops (magic stones, dragon parts) depends on the rank that was rolled
(`ForgingEvents.onDrops`, see economy/drops.py).
"""

import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from packwright.integrations.mushoku_tensei.constants import CLASS, JAR_PATTERN

RANKS = ('F', 'E', 'D', 'C', 'B', 'A', 'S')


def parse(javap_text: str) -> dict:
    """{entity id: {"min", "max", "shape"}} from `javap -p -c -constants` of MonsterKind."""
    out: dict = {}
    current: dict[str, Any] | None = None
    for line in javap_text.splitlines():
        text = re.search(r'// String (\w+)$', line)
        if text and current is None and text.group(1).isupper():
            current = {'name': text.group(1), 'id': None, 'ranks': [], 'shape': None}
            continue
        if current is None:
            continue
        text = re.search(r'// String (\w+)$', line)
        if text and current['id'] is None:
            current['id'] = text.group(1)
            continue
        rank = re.search(r'Field com/finndoesminecraft/mushokutensei/guild/GuildRank\.(\w):', line)
        if rank and len(current['ranks']) < 2:
            current['ranks'].append(rank.group(1))
        shape = re.search(r'MonsterKind\$Shape\.(\w+):', line)
        if shape and current['shape'] is None:
            current['shape'] = shape.group(1)
        if 'putstatic' in line and len(current['ranks']) == 2:
            out['mushoku_tensei:' + current['id']] = {
                'min': current['ranks'][0],
                'max': current['ranks'][1],
                'shape': current['shape'],
            }
            current = None
    return out


def dump(jar: str | Path) -> dict:
    """The rank range of every monster in the jar."""
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(jar) as z:
            z.extract(CLASS + '.class', tmp)
        text = subprocess.run(
            ['javap', '-p', '-c', '-constants', '-cp', tmp, CLASS.replace('/', '.')],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    return parse(text)


def main() -> None:
    """Run from a pack folder: reads cache/jars and writes data/."""
    jar = next(Path('cache/jars').glob(JAR_PATTERN))
    data = dump(jar)
    Path('data/mob_ranks.json').write_text(json.dumps(data, indent=1, sort_keys=True), encoding='utf-8', newline='\n')
    print('%d creatures' % len(data))


if __name__ == '__main__':
    main()
