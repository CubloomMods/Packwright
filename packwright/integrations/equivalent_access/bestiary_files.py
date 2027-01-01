"""Equivalent Access Bestiary files that give only chosen creatures of a mod a Summoning Sigil."""

from collections.abc import Sequence

from packwright.integrations.equivalent_access.bestiary_creature import BestiaryCreature


def bestiary_files(mod: str, creatures: Sequence[BestiaryCreature]) -> dict[str, dict[str, object]]:
    """Each file by folder: `settings.json` takes the mod's sigils away and a file per creature gives one back.

    `creatures` are creatures of that mod; raises ValueError on another mod's id, a repeat, or a milestone the mod
    would refuse or never pay.
    """
    if len({creature.id for creature in creatures}) != len(creatures):
        raise ValueError('a creature is listed twice')
    own: dict[str, object] = {}
    for creature in creatures:
        namespace, _, name = creature.id.partition(':')
        if namespace != mod or not name:
            raise ValueError(f'{creature.id} is not a creature of {mod}')
        own[name + '.json'] = _file(creature)
    return {'': {'settings.json': {'mods': {mod: {'sigil': False}}}}, f'creatures/{mod}': own}


def _file(creature: BestiaryCreature) -> dict[str, object]:
    """The content of one creature's file."""
    names = [milestone.name for milestone in creature.milestones]
    if len(set(names)) != len(names):
        raise ValueError(f'{creature.id} names a milestone twice')
    if any(milestone.kills < 1 or milestone.coins < 1 for milestone in creature.milestones):
        raise ValueError(f'{creature.id} has a milestone without kills or coins')
    content: dict[str, object] = {'sigil': True}
    if creature.boss:
        content['boss'] = True
    if creature.milestones:
        content['milestones'] = [{'name': m.name, 'kills': m.kills, 'coins': m.coins} for m in creature.milestones]
    return content
