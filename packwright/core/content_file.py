"""Reading a pack's content files."""

import json
from pathlib import Path

from packwright.core.content_error import ContentError


def read_json(file: Path) -> dict:
    """A JSON file's object. Raises ContentError when it is missing, broken or not an object."""
    try:
        content = json.loads(file.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise ContentError(f'{file}: {error}') from error
    if not isinstance(content, dict):
        raise ContentError(f'{file}: an object was expected')
    return content
