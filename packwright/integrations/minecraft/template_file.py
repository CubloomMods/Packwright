"""The structure file a building is saved in (.nbt, gzipped)."""

import gzip
import io
import zlib
from pathlib import Path
from typing import cast

from packwright.core.constants.landmarks import BYTE, COMPOUND, DOUBLE, INT, LIST, STRING
from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Template, TemplateEntity
from packwright.integrations.minecraft.nbt_codec import read_value, write_value


class TemplateFile:
    """Reads and writes structure files; the same building always gives the same bytes."""

    def read(self, path: Path) -> Template:
        """Loads a building; raises InvalidDataError when the file is not a structure file."""
        try:
            stream = io.BytesIO(gzip.decompress(path.read_bytes()))
            if read_value(stream, BYTE) != COMPOUND:
                raise InvalidDataError('the root tag is not a compound')
            read_value(stream, STRING)
            return self.parse(cast(dict, read_value(stream, COMPOUND)))
        except (OSError, EOFError, zlib.error, KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
            raise InvalidDataError(f'{path}: not a readable structure file ({error})') from error

    def parse(self, root: dict) -> Template:
        """Turns the file's tags into a building."""
        palette = [self.state(entry) for entry in root['palette'][1][1]]
        template = Template(tuple(root['size'][1][1]), data_version=root['DataVersion'][1])
        for block in root['blocks'][1][1]:
            position = tuple(block['pos'][1][1])
            template.blocks[position] = palette[block['state'][1]]
            if 'nbt' in block:
                template.block_data[position] = block['nbt'][1]
        for entity in root.get('entities', (LIST, (0, [])))[1][1]:
            template.entities.append(
                TemplateEntity(tuple(entity['pos'][1][1]), tuple(entity['blockPos'][1][1]), entity['nbt'][1])
            )
        return template

    def state(self, entry: dict) -> BlockState:
        """One palette entry as a block state."""
        properties = entry.get('Properties', (COMPOUND, {}))[1]
        return BlockState(entry['Name'][1], tuple(sorted((key, value[1]) for key, value in properties.items())))

    def write(self, template: Template, path: Path) -> None:
        """Saves a building, ordered by height so two saves of it are identical."""
        palette: dict[BlockState, int] = {}
        blocks = []
        for position in sorted(template.blocks, key=lambda at: (at[1], at[2], at[0])):
            state = template.blocks[position]
            block: dict[str, tuple[int, object]] = {
                'pos': (LIST, (INT, list(position))),
                'state': (INT, palette.setdefault(state, len(palette))),
            }
            if position in template.block_data:
                block['nbt'] = (COMPOUND, template.block_data[position])
            blocks.append(block)
        entities = [
            {
                'pos': (LIST, (DOUBLE, list(entity.position))),
                'blockPos': (LIST, (INT, list(entity.block))),
                'nbt': (COMPOUND, entity.data),
            }
            for entity in template.entities
        ]
        entries = []
        for state in palette:
            entry: dict[str, tuple[int, object]] = {'Name': (STRING, state.name)}
            if state.properties:
                entry['Properties'] = (COMPOUND, {key: (STRING, value) for key, value in state.properties})
            entries.append(entry)
        root = {
            'DataVersion': (INT, template.data_version),
            'size': (LIST, (INT, list(template.size))),
            'palette': (LIST, (COMPOUND, entries)),
            'blocks': (LIST, (COMPOUND, blocks)),
            'entities': (LIST, (COMPOUND, entities)),
        }
        stream = io.BytesIO()
        write_value(stream, BYTE, COMPOUND)
        write_value(stream, STRING, '')
        write_value(stream, COMPOUND, root)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(gzip.compress(stream.getvalue(), mtime=0))
