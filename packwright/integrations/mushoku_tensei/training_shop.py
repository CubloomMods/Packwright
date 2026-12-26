"""The Training shop: a repeatable Summoning Sigil for each creature, sold after the player has defeated one."""

from packwright.integrations.mushoku_tensei.drops import code_drop_chances
from packwright.shared.emc_values import EmcValues


def display_name(creature: str) -> str:
    """Turns a creature id such as `red_dragon` into `Red Dragon`."""
    return creature.replace('_', ' ').title()


def item_name(item: str) -> str:
    """Turns an item id into a readable name, with dragon scales named by their dragon."""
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
