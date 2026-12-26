from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass
from pathlib import Path


def read_ratchet(path: Path) -> set[str]:
    """The tolerated errors: one finding key per line, `#` starts a comment."""
    return {
        line.strip()
        for line in Path(path).read_text(encoding='utf-8').splitlines()
        if line.strip() and not line.startswith('#')
    }
