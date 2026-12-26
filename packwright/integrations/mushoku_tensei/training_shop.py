"""The Training shop: a repeatable Summoning Sigil for each creature, sold after the player has defeated one."""

from collections.abc import Sequence

from packwright.features.economy.training import TrainingPrices
from packwright.integrations.equivalent_access import items, shops
from packwright.integrations.mushoku_tensei.drops import code_drop_chances
from packwright.shared.emc_values import EmcValues


def display_name(creature: str) -> str:
    """A creature id as a name."""
    return creature.replace('_', ' ').title()


def item_name(item: str) -> str:
    """An item id as a name."""
    name = item.split(':', 1)[1]
    if name.startswith('dragon_scale_'):
        kind = name[len('dragon_scale_') :]
        return kind.replace('_', ' ').title() + (' Dragon Scale' if kind in ('red', 'blue', 'earth') else ' Scale')
    return name.replace('_', ' ').title()


def drop_lines(creature: str, entry: dict | None, emc: EmcValues, keep: float) -> list[str]:
    """What a summoned creature may drop beyond its usual loot, one short line each ("Lesser Magic Stone: up to 10%"), most valuable first.
    The sums are the player's: the item's own tooltip shows its EMC and the row shows the price."""
    lines = []
    for item, chance in sorted(code_drop_chances(creature, entry).items(), key=lambda kv: -emc.of(kv[0])):
        lines.append('%s: up to %d%%' % (item_name(item), max(1, round(chance * keep * 100))))
    return lines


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
        """The row of one creature."""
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
