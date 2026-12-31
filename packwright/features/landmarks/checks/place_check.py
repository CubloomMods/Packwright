"""One automated rule a place is held to."""

from typing import Protocol

from packwright.features.landmarks.model import Landmark, Template


class PlaceCheck(Protocol):
    """Finds where a place breaks one rule."""

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """What is wrong, one sentence each; empty when the place passes."""
