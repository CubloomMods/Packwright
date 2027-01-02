"""The value file of a pack: plain items, spell tomes by their rank and forged gear."""

from collections.abc import Mapping, Sequence

from packwright.core.content_error import ContentError
from packwright.integrations.equivalent_access.values_file import VariantPrices, values_file
from packwright.integrations.mushoku_tensei.economy_content.gear_values import gear_values


def tome_prices(tomes: Mapping, spells: Sequence[Mapping[str, str]]) -> VariantPrices:
    """Every spell's tome, priced by the spell's rank. Raises ContentError on a rank with no price."""
    by_rank = tomes['byRank']
    unknown = sorted({spell['rank'] for spell in spells} - set(by_rank))
    if unknown:
        raise ContentError(f'no tome price for the ranks {unknown}')
    prices = {spell['id']: by_rank[spell['rank']] for spell in spells}
    return VariantPrices(tomes['item'], tomes['component'], prices, tomes['learns'])


def item_values(values: Mapping, gear: Mapping, spells: Sequence[Mapping[str, str]]) -> dict[str, object]:
    """The content of the value file, from `values.json`, `gear.json` and the game's spell dump."""
    try:
        entries = values_file(values['items'], (tome_prices(values['tomes'], spells),))['values']
        assert isinstance(entries, dict)
        # Selling one of these teaches something else, so selling it never lets the player buy more.
        for item, learns in values['sellingTeaches'].items():
            entries[item] = {'value': values['items'][item], 'learns': learns}
    except KeyError as error:
        raise ContentError(f'values.json lacks {error}') from error
    entries.update(gear_values(gear))
    return {'values': entries}
