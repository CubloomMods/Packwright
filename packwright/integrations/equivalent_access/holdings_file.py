"""The Equivalent Access Estate file: a pack's holdings in place of some of the mod's own."""

from collections.abc import Sequence

from packwright.integrations.equivalent_access.holding import Holding


def holdings_file(holdings: Sequence[Holding], removed: Sequence[str] = ()) -> dict[str, object]:
    """The content of `estate/holdings.json`.

    Raises ValueError on an id used twice, a holding with nothing to cost or earn, a growth of 0 or less, or a tier
    the mod would refuse.
    """
    ids = [holding.id for holding in holdings] + list(removed)
    if len(set(ids)) != len(ids):
        raise ValueError(f'a holding id is used twice in {ids}')
    entries: list[dict[str, object]] = [{'id': name, 'remove': True} for name in removed]
    for holding in holdings:
        if holding.base_cost < 1 or holding.income_per_minute < 1 or holding.max_owned < 1:
            raise ValueError(f'{holding.id} needs a cost, a yield and room for one')
        if holding.cost_growth <= 0:
            raise ValueError(f'{holding.id} needs a growth above 0')
        if any(at < 1 or percent < 0 or cap < 1 for at, percent, cap in holding.tiers):
            raise ValueError(f'{holding.id} needs tiers from 1 owned, with no loss and some storage')
        entries.append(
            {
                'id': holding.id,
                'name': holding.name,
                'icon': holding.icon,
                'baseCost': holding.base_cost,
                'incomePerMinute': holding.income_per_minute,
                'costGrowth': holding.cost_growth,
                'maxOwned': holding.max_owned,
                'scene': holding.scene,
                'tiers': [{'at': at, 'percent': more, 'capMinutes': cap} for at, more, cap in holding.tiers],
            }
        )
    return {'holdings': entries}
