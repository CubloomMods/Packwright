"""Where saved buildings are read from and written to."""

from pathlib import Path
from typing import Protocol

from packwright.features.landmarks.model.template import Template


class TemplateStore(Protocol):
    """Reads and writes saved buildings."""

    def read(self, path: Path) -> Template:
        """Load the building at a path."""

    def write(self, template: Template, path: Path) -> None:
        """Save a building at a path."""
