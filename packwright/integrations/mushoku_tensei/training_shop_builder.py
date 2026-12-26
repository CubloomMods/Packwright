from collections.abc import Sequence

from packwright.integrations.equivalent_access import items, shops
from packwright.integrations.mushoku_tensei.training_prices import TrainingPrices
from packwright.integrations.mushoku_tensei.training_shop import display_name, drop_lines
from packwright.shared.emc_values import EmcValues


class TrainingShopBuilder:
    """Builds the shop from the creatures, their prices and their drops."""

    def __init__(self, prices: TrainingPrices, emc: EmcValues, ranks: dict, keep: float, unlock_kills: int) -> None:
        """Price with `prices`; `keep` is how often a summon keeps the drops Mineshoku adds in code."""
        self.prices = prices
        self.emc = emc
        self.ranks = ranks
        self.keep = keep
        self.unlock_kills = unlock_kills

    def entry(self, category: str, creature: str) -> dict:
        """The row that sells the sigil of one creature."""
        return shops.training_entry(
            entry_id=creature,
            category=category,
            name=display_name(creature),
            note='Sigil',
            price=self.prices.price(creature),
            unlock_stat='killed:mushoku_tensei:' + creature,
            unlock_value=self.unlock_kills,
            details=drop_lines(creature, self.ranks.get('mushoku_tensei:' + creature), self.emc, self.keep),
            stack=items.shop_stack(items.summon_sigil('mushoku_tensei:' + creature)),
        )

    def build(self, categories: Sequence) -> dict:
        """The whole shop; `categories` are (id, name, icon, creatures)."""
        return shops.shop(
            shop_id='training',
            title='Training',
            icon='minecraft:iron_sword',
            order=25,
            categories=[shops.category(c, n, i) for c, n, i, _ in categories],
            entries=[
                self.entry(category, creature) for category, _, _, creatures in categories for creature in creatures
            ],
        )
