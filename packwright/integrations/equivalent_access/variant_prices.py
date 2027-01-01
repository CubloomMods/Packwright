"""One item id that is many things, priced by a data component, such as a spell tome by its spell."""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class VariantPrices:
    """The price of each variant of an item, and what selling one teaches instead of the variant itself."""

    # The item the variants share.
    item: str
    # The data component that tells them apart.
    component: str
    # What each variant is worth, by the component's value.
    prices: Mapping[str, int]
    # The item a sale teaches, so the variant can never be bought back.
    learns: str
