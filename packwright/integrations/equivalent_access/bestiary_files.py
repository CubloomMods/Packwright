"""Equivalent Access Bestiary files that give only chosen creatures of a mod a Summoning Sigil."""

from collections.abc import Sequence


def bestiary_files(mod: str, creatures: Sequence[str]) -> dict[str, dict[str, object]]:
    """Each file by folder: `settings.json` takes the mod's sigils away and a file per creature gives one back.

    `creatures` are ids of that mod; raises ValueError on another mod's id or a repeat.
    """
    if len(set(creatures)) != len(creatures):
        raise ValueError('a creature is listed twice')
    own: dict[str, object] = {}
    for creature in creatures:
        namespace, _, name = creature.partition(':')
        if namespace != mod or not name:
            raise ValueError(f'{creature} is not a creature of {mod}')
        own[name + '.json'] = {'sigil': True}
    return {'': {'settings.json': {'mods': {mod: {'sigil': False}}}}, f'creatures/{mod}': own}
