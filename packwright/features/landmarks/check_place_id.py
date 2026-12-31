"""What a place id may look like."""

import re

from packwright.core.errors import InvalidDataError

_PLACE_ID = re.compile(r'[a-z][a-z0-9_]*')


def check_place_id(place: str) -> None:
    """Raises InvalidDataError unless the id is snake_case and starts with a letter."""
    if not _PLACE_ID.fullmatch(place):
        raise InvalidDataError(f'"{place}" is not a place id: use lower case letters, digits and underscores')
