"""Reads and writes NBT, the game's binary tag format. A tag is a pair of its type id and its value."""

import struct
from typing import IO, cast

from packwright.core.constants.landmarks import (
    BYTE,
    BYTE_ARRAY,
    COMPOUND,
    DOUBLE,
    FLOAT,
    INT,
    INT_ARRAY,
    LIST,
    LONG,
    LONG_ARRAY,
    SHORT,
    STRING,
)
from packwright.core.errors import InvalidDataError

_NUMBERS = {BYTE: '>b', SHORT: '>h', INT: '>i', LONG: '>q', FLOAT: '>f', DOUBLE: '>d'}
_ARRAYS = {BYTE_ARRAY: 'b', INT_ARRAY: 'i', LONG_ARRAY: 'q'}


def _exactly(stream: IO[bytes], count: int) -> bytes:
    """The next `count` bytes; raises InvalidDataError when the data ends early."""
    data = stream.read(count)
    if len(data) != count:
        raise InvalidDataError('the NBT data ends early')
    return data


def read_value(stream: IO[bytes], kind: int) -> object:
    """Reads one value of a tag type; raises InvalidDataError on an unknown type or short data."""
    if kind in _NUMBERS:
        return struct.unpack(_NUMBERS[kind], _exactly(stream, struct.calcsize(_NUMBERS[kind])))[0]
    if kind == STRING:
        return _exactly(stream, struct.unpack('>H', _exactly(stream, 2))[0]).decode('utf-8')
    if kind == LIST:
        item_kind = cast(int, read_value(stream, BYTE))
        return item_kind, [read_value(stream, item_kind) for _ in range(cast(int, read_value(stream, INT)))]
    if kind == COMPOUND:
        compound = {}
        while child := cast(int, read_value(stream, BYTE)):
            name = read_value(stream, STRING)
            compound[name] = (child, read_value(stream, child))
        return compound
    if kind in _ARRAYS:
        count = cast(int, read_value(stream, INT))
        layout = f'>{count}{_ARRAYS[kind]}'
        return list(struct.unpack(layout, _exactly(stream, struct.calcsize(layout))))
    raise InvalidDataError(f'unknown NBT tag type {kind}')


def write_value(stream: IO[bytes], kind: int, value: object) -> None:
    """Writes one value of a tag type."""
    if kind in _NUMBERS:
        stream.write(struct.pack(_NUMBERS[kind], cast(float, value)))
    elif kind == STRING:
        encoded = cast(str, value).encode('utf-8')
        stream.write(struct.pack('>H', len(encoded)) + encoded)
    elif kind == LIST:
        item_kind, items = cast(tuple[int, list[object]], value)
        write_value(stream, BYTE, item_kind)
        write_value(stream, INT, len(items))
        for item in items:
            write_value(stream, item_kind, item)
    elif kind == COMPOUND:
        for name, (child, child_value) in cast(dict[str, tuple[int, object]], value).items():
            write_value(stream, BYTE, child)
            write_value(stream, STRING, name)
            write_value(stream, child, child_value)
        write_value(stream, BYTE, 0)
    elif kind in _ARRAYS:
        numbers = cast(list[int], value)
        write_value(stream, INT, len(numbers))
        stream.write(struct.pack(f'>{len(numbers)}{_ARRAYS[kind]}', *numbers))
    else:
        raise InvalidDataError(f'unknown NBT tag type {kind}')
