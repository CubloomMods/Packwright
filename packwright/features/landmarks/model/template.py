"""A saved building: its blocks, their saved contents and its entities."""

from dataclasses import dataclass, field

from packwright.features.landmarks.model.block_state import BlockState
from packwright.features.landmarks.model.template_entity import TemplateEntity


@dataclass
class Template:
    """A building that can be read and edited block by block. A position it does not list keeps the world's block."""

    # Width, height and depth.
    size: tuple[int, int, int]
    # The block at each listed position.
    blocks: dict[tuple[int, int, int], BlockState] = field(default_factory=dict)
    # Saved tags of blocks that hold something, such as a chest.
    block_data: dict[tuple[int, int, int], dict] = field(default_factory=dict)
    # The saved entities.
    entities: list[TemplateEntity] = field(default_factory=list)
    # The game's data version the file was saved with.
    data_version: int = 3955

    def block(self, position: tuple[int, int, int]) -> BlockState | None:
        """The block listed at a position, or None where the world's block stays."""
        return self.blocks.get(position)

    def put(self, position: tuple[int, int, int], state: BlockState) -> None:
        """Lists a block at a position and drops what the old one held.

        Raises ValueError outside the size.
        """
        if not all(0 <= value < limit for value, limit in zip(position, self.size, strict=True)):
            raise ValueError(f'position {position} is outside the template of size {self.size}')
        self.blocks[position] = state
        self.block_data.pop(position, None)
