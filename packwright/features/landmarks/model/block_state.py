"""One kind of block and the properties that place it."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BlockState:
    """A block id with its properties, such as which way a stair faces."""

    # The namespaced block id.
    name: str
    # Property names and values, sorted by name.
    properties: tuple[tuple[str, str], ...] = ()
