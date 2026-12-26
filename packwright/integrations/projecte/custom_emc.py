"""ProjectE's custom_emc.json."""

import json
from pathlib import Path


def write_custom_emc(path: Path, values: dict[str, int], comment: str) -> None:
    """Writes the EMC values ProjectE should use, sorted so changes are easy to compare."""
    content = {'comment': comment, 'entries': [{'id': k, 'emc': v} for k, v in sorted(values.items())]}
    path.write_text(json.dumps(content, indent=1), encoding='utf-8')
