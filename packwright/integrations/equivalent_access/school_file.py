"""One Equivalent Access skill school: `skills/<school>.json`."""

from collections.abc import Sequence

# What the mod draws; more would be left out, so it is refused.
RANKS = 7
SKILLS = 13


def school_file(
    name: str, icon: str, color: str, order: int, facts: dict[str, str], ranks: Sequence[dict[str, object]]
) -> dict[str, object]:
    """The content of a school's file.

    Raises ValueError on more ranks or skills than the mod draws, or a rank or skill id used twice.
    """
    if len(ranks) > RANKS:
        raise ValueError(f'{name} has {len(ranks)} ranks; the mod draws {RANKS}')
    ids: set[object] = set()
    skills: set[object] = set()
    for rank in ranks:
        own = rank['skills']
        assert isinstance(own, list)
        if len(own) > SKILLS:
            raise ValueError(f'{name} {rank["id"]} has {len(own)} skills; the mod draws {SKILLS}')
        if rank['id'] in ids:
            raise ValueError(f'{name} has the rank {rank["id"]} twice')
        ids.add(rank['id'])
        for skill in own:
            if skill['id'] in skills:
                raise ValueError(f'{name} has the skill {skill["id"]} twice')
            skills.add(skill['id'])
    return {'name': name, 'icon': icon, 'color': color, 'order': order, 'facts': facts, 'ranks': list(ranks)}
