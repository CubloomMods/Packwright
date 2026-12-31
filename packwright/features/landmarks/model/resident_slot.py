"""A group of residents of the same kind."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ResidentSlot:
    """Who lives at some positions of a place."""

    # The slot's name in the landmark file.
    name: str
    # The namespaced entity id.
    entity: str
    # Where each one stands in the template.
    positions: tuple[tuple[int, int, int], ...]
