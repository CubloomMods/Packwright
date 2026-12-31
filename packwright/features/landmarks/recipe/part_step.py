"""Places a saved part."""

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import Template
from packwright.features.landmarks.recipe.shift_template import shift_template


class PartStep:
    """Puts a saved building at a position. It may cover earlier parts only when told to."""

    def __init__(self, part: Template, at: tuple[int, int, int], over: bool) -> None:
        """Place `part` with its corner at `at`; `over` lets it replace blocks already there."""
        self.part = part
        self.at = at
        self.over = over

    def apply(self, template: Template) -> None:
        """Copies the part in, growing the building to fit; raises InvalidDataError on a refused overlap."""
        if min(self.at) < 0:
            raise InvalidDataError(f'a part cannot start at {list(self.at)}')
        copy = Template(self.part.size, dict(self.part.blocks), dict(self.part.block_data), list(self.part.entities))
        shift_template(copy, self.at)
        taken = sorted(copy.blocks.keys() & template.blocks.keys())
        if taken and not self.over:
            raise InvalidDataError(f'the part at {list(self.at)} overlaps another at {list(taken[0])}')
        for at in taken:
            template.block_data.pop(at, None)
        template.entities = [entity for entity in template.entities if entity.block not in copy.blocks]
        if not template.blocks:
            template.data_version = self.part.data_version
        template.blocks |= copy.blocks
        template.block_data |= copy.block_data
        template.entities += copy.entities
        width, height, depth = (max(template.size[axis], self.at[axis] + self.part.size[axis]) for axis in range(3))
        template.size = (width, height, depth)
