"""What Mineshoku's forged weapons, tools and armour sell for, by material and quality.

Players can forge this gear and the economy mod cannot see those recipes. Each part is priced by the units of
material it took, and the pack sets what one unit is worth and what each quality multiplies it by.
"""

from collections.abc import Mapping

from packwright.core.content_error import ContentError


def part_rules(component: str, materials: Mapping[str, int], parts: list[int]) -> list[dict[str, object]]:
    """One rule for each part, in the order the game lists the materials: its units times the unit price."""
    return [
        {
            'each': component,
            'field': f'materials.{position}',
            'prices': {material: price * units for material, price in materials.items()},
        }
        for position, units in enumerate(parts)
    ]


def gear_values(content: Mapping) -> dict[str, object]:
    """The value entries of every forged item in `gear.json`. Selling teaches nothing, so none can be bought."""
    try:
        return {
            f'mushoku_tensei:forged_{item}': {
                'learns': False,
                'rules': [
                    *part_rules(content['component'], content['materialPrices'], parts),
                    {'by': content['component'], 'field': 'quality', 'times': content['qualityTimes']},
                ],
            }
            for item, parts in content['parts'].items()
        }
    except KeyError as error:
        raise ContentError(f'gear.json lacks {error}') from error
