"""Makes a building from a recipe."""

from collections.abc import Sequence

from packwright.features.landmarks.model import Template
from packwright.features.landmarks.recipe.build_step import BuildStep


class Builder:
    """Runs the steps of one recipe in order."""

    def __init__(self, steps: Sequence[BuildStep]) -> None:
        """Build with `steps`."""
        self.steps = steps

    def build(self) -> Template:
        """The finished building, starting from nothing."""
        template = Template((0, 0, 0))
        for step in self.steps:
            step.apply(template)
        return template
