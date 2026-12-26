"""Dumps what Mineshoku's creatures drop (the entity loot tables in the pinned mod jar) into data/mob_loot.json:
{entity id: [pool, ...]}, a pool being {"rolls": n, "entries": [{"item", "weight", "min", "max"}]} (an entry with no item is an empty roll).
A conditional pool also has "chance" (how often it rolls) and/or "player_only" (only a player's kill rolls it).

Only the plain shape these tables use is understood (fixed or uniform `set_count`); anything else stops the dump rather than guess.
Stones, dragon parts and other rare drops that Mineshoku adds in code are NOT in the tables (see docs/KNOWN_ISSUES.md).
"""

import json
import zipfile
from pathlib import Path

from packwright.integrations.mushoku_tensei.constants import JAR_PATTERN, PREFIX


def count_range(functions: list) -> tuple:
    """The smallest and largest number of items a loot entry drops."""
    low: float = 1
    high: float = 1
    for f in functions or ():
        if f['function'] != 'minecraft:set_count':
            raise ValueError('unsupported loot function ' + f['function'])
        c = f['count']
        low, high = (c, c) if isinstance(c, (int, float)) else (c['min'], c['max'])
        if not isinstance(c, (int, float)) and c.get('type') != 'minecraft:uniform':
            raise ValueError('unsupported count ' + json.dumps(c))
    return low, high


def pool_conditions(conditions: list) -> dict:
    """What a pool's conditions add to it: the chance it rolls, and whether only a player's kill rolls it."""
    out: dict = {}
    for condition in conditions:
        if condition['condition'] == 'minecraft:killed_by_player':
            out['player_only'] = True
        elif condition['condition'] == 'minecraft:random_chance' and isinstance(condition['chance'], (int, float)):
            out['chance'] = out.get('chance', 1) * condition['chance']
        else:
            raise ValueError('unsupported pool condition ' + json.dumps(condition))
    return out


def parse_table(table: dict) -> list:
    """Reduces a loot table to its pools, each with items, chances and counts.

    Raises on a kind of entry or condition it does not understand.
    """
    pools = []
    for pool in table.get('pools', ()):
        entries = []
        for e in pool['entries']:
            if e['type'] == 'minecraft:empty':
                entries.append({'item': None, 'weight': e.get('weight', 1), 'min': 0, 'max': 0})
            elif e['type'] == 'minecraft:item':
                low, high = count_range(e.get('functions'))
                entries.append({'item': e['name'], 'weight': e.get('weight', 1), 'min': low, 'max': high})
            else:
                raise ValueError('unsupported entry ' + e['type'])
        pools.append({'rolls': pool.get('rolls', 1), 'entries': entries, **pool_conditions(pool.get('conditions', ()))})
    return pools


def dump(jar: str | Path) -> dict:
    """Reads every creature's loot table out of the Mineshoku jar."""
    out = {}
    with zipfile.ZipFile(jar) as z:
        for name in sorted(z.namelist()):
            if name.startswith(PREFIX) and name.endswith('.json'):
                out['mushoku_tensei:' + name[len(PREFIX) : -5]] = parse_table(json.loads(z.read(name)))
    return out


def main() -> None:
    """Run from a pack folder: reads cache/jars and writes data/."""
    jar = next(Path('cache/jars').glob(JAR_PATTERN))
    data = dump(jar)
    Path('data/mob_loot.json').write_text(json.dumps(data, indent=1, sort_keys=True), encoding='utf-8', newline='\n')
    print('%d creatures' % len(data))


if __name__ == '__main__':
    main()
