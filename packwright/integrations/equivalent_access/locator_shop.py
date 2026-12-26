"""The Places shop: a replacement Surveyor's Compass for every place a quest book hands one out for."""

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

from packwright.integrations.equivalent_access import items, shops
from packwright.integrations.equivalent_access.rewards import Compass

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter


def targets(chapters: Sequence[Chapter]) -> list[str]:
    """Every compass target of the book, in the order the book first hands it out."""
    seen: list[str] = []
    for chapter in chapters:
        for quest in chapter.quests():
            for reward in quest.rewards:
                if isinstance(reward, Compass) and reward.target not in seen:
                    seen.append(reward.target)
    return seen


def build(chapters: Sequence[Chapter], places: Mapping[str, tuple]) -> dict:
    """The shop; `places` maps a target to (name, price), and an unknown target raises."""
    entries = [
        shops.locator_entry(
            entry_id=target.replace('#', 'tag_').replace(':', '__'),
            category='places',
            name=places[target][0],
            note='Compass',
            price=places[target][1],
            stack=items.shop_stack(items.surveyor_compass(target)),
        )
        for target in targets(chapters)
    ]
    return shops.shop(
        shop_id='locator',
        title='Places',
        icon='minecraft:compass',
        order=30,
        categories=[shops.category('places', 'Places', 'minecraft:compass')],
        entries=entries,
    )
