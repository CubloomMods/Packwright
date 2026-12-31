"""A place's recipe.json: the steps that make its building."""

import json
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState
from packwright.features.landmarks.ports import TemplateStore
from packwright.features.landmarks.read_position import read_position
from packwright.features.landmarks.recipe.build_step import BuildStep
from packwright.features.landmarks.recipe.fill_step import FillStep
from packwright.features.landmarks.recipe.margin_step import MarginStep
from packwright.features.landmarks.recipe.part_step import PartStep


class RecipeFile:
    """Reads recipes. Part files are named relative to the recipe's folder."""

    def __init__(self, templates: TemplateStore) -> None:
        """Load parts with `templates`."""
        self.templates = templates

    def read(self, path: Path) -> list[BuildStep]:
        """The steps in order; raises InvalidDataError on a file that is not a recipe."""
        try:
            entries = json.loads(path.read_text(encoding='utf-8'))['steps']
            if not entries:
                raise ValueError('it has no steps')
            return [self.step(entry, path.parent) for entry in entries]
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            raise InvalidDataError(f'{path}: not a readable recipe ({error!r})') from error

    def step(self, entry: dict, folder: Path) -> BuildStep:
        """One entry: a "part", a "margin" or a "fill"."""
        if 'part' in entry:
            part = self.templates.read(folder / entry['part'])
            return PartStep(part, read_position(entry.get('at', (0, 0, 0))), entry.get('over', False))
        if 'margin' in entry:
            width = entry['margin']['width']
            if type(width) is not int or width < 1:
                raise ValueError(f'{width!r} is not a margin width')
            return MarginStep(width, self.state(entry['margin']))
        if 'fill' in entry:
            box = entry['fill']
            return FillStep(read_position(box['from']), read_position(box['to']), self.state(box))
        raise ValueError(f'unknown step {sorted(entry)}')

    def state(self, entry: dict) -> BlockState:
        """The block an entry names, with its properties."""
        return BlockState(entry['block'], tuple(sorted(entry.get('properties', {}).items())))
