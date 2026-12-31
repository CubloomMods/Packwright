import gzip
import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.model import BlockState, Template, TemplateEntity
from packwright.integrations.minecraft.template_file import TemplateFile


class TemplateFileTests(unittest.TestCase):
    """Class TemplateFile behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'house.nbt'
        self.template = Template((2, 2, 1))
        self.template.put((0, 0, 0), BlockState('minecraft:chest', (('facing', 'north'),)))
        self.template.put((1, 0, 0), BlockState('minecraft:air'))
        self.template.block_data[(0, 0, 0)] = {'LootTable': (8, 'a:b'), 'Seed': (4, 7), 'Ids': (11, [1, 2])}
        self.template.entities.append(
            TemplateEntity((0.5, 1.0, 0.03125), (0, 1, 0), {'id': (8, 'minecraft:item_frame')})
        )

    def test_read_gives_back_what_write_saved(self) -> None:
        TemplateFile().write(self.template, self.path)
        self.assertEqual(TemplateFile().read(self.path), self.template)

    def test_write_saves_the_same_bytes_for_the_same_building(self) -> None:
        TemplateFile().write(self.template, self.path)
        first = self.path.read_bytes()
        TemplateFile().write(TemplateFile().read(self.path), self.path)
        self.assertEqual(self.path.read_bytes(), first)

    def test_read_rejects_a_file_that_is_not_a_structure(self) -> None:
        for content in (b'plain text', gzip.compress(b''), gzip.compress(bytes([10, 0, 0, 0]))):
            self.path.write_bytes(content)
            with self.assertRaises(InvalidDataError):
                TemplateFile().read(self.path)

    def test_put_rejects_a_position_outside_the_size(self) -> None:
        with self.assertRaises(ValueError):
            self.template.put((2, 0, 0), BlockState('minecraft:stone'))

    def test_put_drops_what_the_old_block_held(self) -> None:
        self.template.put((0, 0, 0), BlockState('minecraft:stone'))
        self.assertNotIn((0, 0, 0), self.template.block_data)


if __name__ == '__main__':
    unittest.main()
