"""What Mineshoku's forged weapons, tools and armour sell for, by material and quality.

Players can forge this gear and the economy mod cannot see those recipes, so a piece must never sell for more than
the material in it. The mod adds one price for each part of a priced material.
"""

from collections.abc import Mapping, Sequence

from packwright.core.content_error import ContentError


def small(parts: Sequence[int]) -> bool:
    """True when full prices could pay more than the materials, so each part sells for half.

    A full price is half a material unit; at the best quality each part then pays two units.
    """
    return 2 * len(parts) > sum(parts)


def prices(materials: Mapping[str, int], parts: Sequence[int]) -> dict[str, int]:
    """The price of each material in one part of an item made of these parts."""
    return {material: price // 2 if small(parts) else price for material, price in materials.items()}


def gear_values(content: Mapping) -> dict[str, object]:
    """The value entries of every forged item in `gear.json`. Selling teaches nothing, so none can be bought."""
    try:
        return {
            f'mushoku_tensei:forged_{item}': {
                'learns': False,
                'rules': [
                    {
                        'each': content['component'],
                        'field': 'materials',
                        'prices': prices(content['materialPrices'], parts),
                    },
                    {'by': content['component'], 'field': 'quality', 'times': content['qualityTimes']},
                ],
            }
            for item, parts in content['parts'].items()
        }
    except KeyError as error:
        raise ContentError(f'gear.json lacks {error}') from error
