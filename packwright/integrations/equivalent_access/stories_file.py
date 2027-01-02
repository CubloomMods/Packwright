"""The Equivalent Access Chronicle file: a pack's stories in place of some of the mod's own."""

from collections.abc import Sequence

from packwright.integrations.equivalent_access.story import Story


def stories_file(stories: Sequence[Story], removed: Sequence[str] = ()) -> dict[str, object]:
    """The content of `chronicle/stories.json`.

    Raises ValueError on an id used twice, a story with nothing to cost or earn, a growth of 0 or less, or a tier
    the mod would refuse.
    """
    ids = [story.id for story in stories] + list(removed)
    if len(set(ids)) != len(ids):
        raise ValueError(f'a story id is used twice in {ids}')
    entries: list[dict[str, object]] = [{'id': name, 'remove': True} for name in removed]
    for story in stories:
        if story.base_cost < 1 or story.income_per_minute < 1 or story.max_owned < 1:
            raise ValueError(f'{story.id} needs a cost, a yield and room for one')
        if story.cost_growth <= 0:
            raise ValueError(f'{story.id} needs a growth above 0')
        if any(at < 1 or percent < 0 or cap < 1 for at, percent, cap in story.tiers):
            raise ValueError(f'{story.id} needs tiers from 1 owned, with no loss and some storage')
        entries.append(
            {
                'id': story.id,
                'name': story.name,
                'icon': story.icon,
                'baseCost': story.base_cost,
                'incomePerMinute': story.income_per_minute,
                'costGrowth': story.cost_growth,
                'maxOwned': story.max_owned,
                'scene': story.scene,
                'tiers': [{'at': at, 'percent': more, 'capMinutes': cap} for at, more, cap in story.tiers],
            }
        )
    return {'stories': entries}
