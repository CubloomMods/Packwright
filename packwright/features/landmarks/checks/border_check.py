"""The land around a place must not show at its edge."""

from packwright.core.constants.landmarks import AIR
from packwright.features.landmarks.model import Landmark, Template


class BorderCheck:
    """A strip round the outside must be flat ground with listed air above."""

    def __init__(self, margin: int) -> None:
        """Ask for a strip `margin` blocks wide."""
        self.margin = margin

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """How many edge columns have no ground, or something other than air above it.

        The ground is the layer that lands at the surface: the second one for a building set one block down.
        """
        width, height, depth = template.size
        level = max(0, -landmark.y_offset)
        bad = 0
        for x in range(width):
            for z in range(depth):
                if min(x, z, width - 1 - x, depth - 1 - z) >= self.margin:
                    continue
                ground = template.block((x, level, z))
                above = (template.block((x, y, z)) for y in range(level + 1, height))
                if ground is None or ground.name == AIR or any(b is None or b.name != AIR for b in above):
                    bad += 1
        return [f'{bad} columns within {self.margin} of the edge are not flat ground with air above'] if bad else []
