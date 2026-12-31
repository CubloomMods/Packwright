"""Finds text that still names a place."""

import re
from pathlib import Path


def files_mentioning(folders: list[Path], word: str) -> list[Path]:
    """The text files under some folders that hold `word` as a whole id; binary files are passed over."""
    pattern = re.compile(rf'(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])', re.IGNORECASE)
    found = []
    for folder in folders:
        for path in sorted(folder.rglob('*')):
            if not path.is_file() or '__pycache__' in path.parts:
                continue
            try:
                text = path.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                continue
            if pattern.search(text):
                found.append(path)
    return found
