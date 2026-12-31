"""The anchor is a block of the building."""

from packwright.core.constants.landmarks import AIR
from packwright.features.landmarks.model import Landmark, Template


class AnchorCheck:
    """The anchor position must hold a block."""

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """Says when the anchor is air or outside the building."""
        block = template.block(landmark.anchor)
        if block is None or block.name == AIR:
            return [f'there is no block at the anchor {list(landmark.anchor)}']
        return []
