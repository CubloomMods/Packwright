"""An entity saved inside a building, such as an item frame."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TemplateEntity:
    """Where a saved entity stands and what it is."""

    # The exact position inside the template.
    position: tuple[float, float, float]
    # The block the entity belongs to.
    block: tuple[int, int, int]
    # The entity's saved tags, kept as the file holds them.
    data: dict
