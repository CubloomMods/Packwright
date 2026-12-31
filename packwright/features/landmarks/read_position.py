"""Positions as data files write them."""


def read_position(value: object) -> tuple[int, int, int]:
    """Three whole numbers; raises ValueError for anything else."""
    if isinstance(value, list | tuple) and len(value) == 3 and all(type(item) is int for item in value):
        return value[0], value[1], value[2]
    raise ValueError(f'{value!r} is not a position of three whole numbers')
