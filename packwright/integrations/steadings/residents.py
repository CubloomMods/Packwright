"""Steadings' config/steadings/residents.json: which entity stands in each resident slot."""

import json
from pathlib import Path


def residents_file(residents: dict[str, str]) -> dict:
    """Says which creature stands in each place a structure reserves for a resident."""
    return {'residents': {slot: {'entity': entity} for slot, entity in residents.items()}}


def write_residents(path: Path, content: dict) -> None:
    """Writes that list where Steadings reads it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=1) + '\n', encoding='utf-8', newline='\n')
