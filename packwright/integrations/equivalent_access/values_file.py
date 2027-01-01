"""An Equivalent Access value file: what items are worth, and what selling one teaches."""

from collections.abc import Mapping

from packwright.integrations.equivalent_access.variant_prices import VariantPrices


def values_file(values: Mapping[str, int], variants: tuple[VariantPrices, ...] = ()) -> dict[str, object]:
    """The content of a value file. A variant that matches no price cannot be sold.

    Raises ValueError on a price below 1, variants with no price or nothing to teach, or an item priced twice.
    """
    entries: dict[str, object] = {}
    for item, price in values.items():
        _check_price(item, price)
        entries[item] = price
    for variant in variants:
        if variant.item in entries:
            raise ValueError(f'{variant.item} is priced twice')
        if not variant.prices or not variant.learns:
            raise ValueError(f'{variant.item} needs prices and an item its sale teaches')
        by_price: dict[int, list[str]] = {}
        for name, price in variant.prices.items():
            _check_price(name, price)
            by_price.setdefault(price, []).append(name)
        entries[variant.item] = {
            'by': variant.component,
            'prices': {str(price): sorted(names) for price, names in sorted(by_price.items())},
            'learns': variant.learns,
        }
    return {'values': entries}


def _check_price(name: str, price: int) -> None:
    """Raises ValueError unless the price is a whole number above 0."""
    if type(price) is not int or price < 1:
        raise ValueError(f'{name} needs a whole price above 0, not {price!r}')
