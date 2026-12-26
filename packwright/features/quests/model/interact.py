from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Interact(Task):
    """Right-click a block or an entity in the world (kind: 'block' or 'entity_type'). Proves the player used it, not just owned it.
    `hint` is appended to the quest description by Book.add; pass '' when the description already says what to do."""

    target: str  # id of the block or creature to right-click
    kind: str = 'block'  # 'block' or 'entity_type'
    # sentence added to the quest text; empty adds none
    hint: str = 'Place it and right-click it to finish this quest.'
