"""One operation of a recipe."""

from typing import Protocol

from packwright.features.landmarks.model import Template


class BuildStep(Protocol):
    """Changes the building as built so far."""

    def apply(self, template: Template) -> None:
        """Do this step on `template`; raises InvalidDataError when it cannot."""
