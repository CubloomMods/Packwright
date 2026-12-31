"""Puts flat ground round a building."""

from packwright.core.constants.landmarks import AIR
from packwright.features.landmarks.model import BlockState, Template
from packwright.features.landmarks.recipe.shift_template import shift_template


class MarginStep:
    """Widens the building on all four sides and fills every gap in its ground."""

    def __init__(self, width: int, ground: BlockState) -> None:
        """Add `width` blocks of `ground` with air above on each side."""
        self.width = width
        self.ground = ground

    def apply(self, template: Template) -> None:
        """Moves the building in by the width, then fills the ground and the air of the new strip."""
        width, height, depth = template.size
        shift_template(template, (self.width, 0, self.width))
        template.size = (width + 2 * self.width, height, depth + 2 * self.width)
        for x in range(template.size[0]):
            for z in range(template.size[2]):
                template.blocks.setdefault((x, 0, z), self.ground)
                if not (self.width <= x < self.width + width and self.width <= z < self.width + depth):
                    for y in range(1, height):
                        template.blocks[(x, y, z)] = BlockState(AIR)
