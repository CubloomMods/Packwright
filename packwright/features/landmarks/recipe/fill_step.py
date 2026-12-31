"""Fills a box with one block."""

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Template


class FillStep:
    """Puts one block through a box, over whatever is there; such as a path."""

    def __init__(self, start: tuple[int, int, int], end: tuple[int, int, int], state: BlockState) -> None:
        """Fill from `start` to `end`, both included, with `state`."""
        self.start = start
        self.end = end
        self.state = state

    def apply(self, template: Template) -> None:
        """Fills the box; raises InvalidDataError when it leaves the building."""
        ranges = [range(first, last + 1) for first, last in zip(self.start, self.end, strict=True)]
        if not all(ranges):
            raise InvalidDataError(f'the box {list(self.start)} to {list(self.end)} is empty')
        for x in ranges[0]:
            for y in ranges[1]:
                for z in ranges[2]:
                    try:
                        template.put((x, y, z), self.state)
                    except ValueError as error:
                        raise InvalidDataError(str(error)) from error
