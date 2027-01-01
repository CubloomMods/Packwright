"""The Equivalent Access compass file: the places a pack adds to the mod's own."""

from packwright.integrations.equivalent_access.compass_place import CompassPlace

# What the compass page has room for.
SHOWN = 6
DANGER = 5


def places_file(places: tuple[CompassPlace, ...]) -> dict[str, object]:
    """The content of `compasses/places.json`.

    Raises ValueError on a repeated id, a place that is not found one way, or more than the page can show.
    """
    entries: list[dict[str, object]] = []
    seen: set[str] = set()
    for place in places:
        _check(place, seen)
        seen.add(place.id)
        entry: dict[str, object] = {'id': place.id}
        if place.command:
            entry |= {'command': place.command, 'result': place.result}
        else:
            entry['structures'] = list(place.structures)
        entry |= {
            'price': place.price,
            'name': place.name,
            'category': place.category,
            'description': place.description,
            'danger': place.danger,
            'residents': list(place.residents),
            'loot': list(place.loot),
            'dimensions': list(place.dimensions),
        }
        entries.append(entry)
    return {'places': entries}


def _check(place: CompassPlace, seen: set[str]) -> None:
    """Raises ValueError on a place the mod would refuse or cut short."""
    if place.id in seen:
        raise ValueError(f'{place.id} is listed twice')
    if bool(place.structures) == bool(place.command):
        raise ValueError(f'{place.id} needs structures or a command, not both')
    if place.command and not place.result:
        raise ValueError(f'{place.id} needs the storage its command answers in')
    if len(place.residents) > SHOWN or len(place.loot) > SHOWN:
        raise ValueError(f'{place.id} shows at most {SHOWN} residents and {SHOWN} items')
    if not 0 <= place.danger <= DANGER or place.price < 0:
        raise ValueError(f'{place.id} needs danger 0 to {DANGER} and a price of 0 or more')
