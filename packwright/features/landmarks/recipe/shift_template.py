"""Moves everything a building holds sideways or up."""

from packwright.core.constants.landmarks import INT
from packwright.features.landmarks.model import Template, TemplateEntity


def shift_entity(entity: TemplateEntity, offset: tuple[int, int, int]) -> TemplateEntity:
    """The entity moved by `offset`, with the block position a hanging entity saves in its tags."""
    data = dict(entity.data)
    for tag, step in zip(('TileX', 'TileY', 'TileZ'), offset, strict=True):
        if tag in data:
            data[tag] = (INT, data[tag][1] + step)
    x, y, z = entity.position
    bx, by, bz = entity.block
    dx, dy, dz = offset
    return TemplateEntity((x + dx, y + dy, z + dz), (bx + dx, by + dy, bz + dz), data)


def shift_template(template: Template, offset: tuple[int, int, int]) -> None:
    """Moves every block and entity by `offset`; the size is not changed."""

    def moved(position: tuple[int, int, int]) -> tuple[int, int, int]:
        """One position after the move."""
        return position[0] + offset[0], position[1] + offset[1], position[2] + offset[2]

    template.blocks = {moved(at): state for at, state in template.blocks.items()}
    template.block_data = {moved(at): data for at, data in template.block_data.items()}
    template.entities = [shift_entity(entity, offset) for entity in template.entities]
