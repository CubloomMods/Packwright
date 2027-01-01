import json
import tempfile
import unittest
from pathlib import Path

from packwright.integrations.mushoku_tensei.economy_content.skill_icons import model_files, numbers, stack, write


class SkillIconsTests(unittest.TestCase):
    """Class SkillIcons behaves correctly"""

    def test_numbers_follow_the_names_and_skip_repeats(self) -> None:
        self.assertEqual(numbers(['b', 'a', 'b']), {'a': 1, 'b': 2})

    def test_a_stack_carries_its_number(self) -> None:
        self.assertEqual(stack(3)['components'], {'minecraft:custom_model_data': 3})

    def test_every_picture_has_a_model_the_book_points_to(self) -> None:
        files = model_files(['m:gui/icon/spell/a', 'm:gui/icons/magic_schools/water'])
        book = files['minecraft/models/item/knowledge_book.json']
        assert isinstance(book, dict)
        for override in book['overrides']:
            self.assertIn('skill_icons/models/' + override['model'].split(':')[1] + '.json', files)

    def test_writes_each_file_under_the_folder(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            write({'a/b.json': {'x': 1}}, Path(scratch))
            self.assertEqual(json.loads((Path(scratch) / 'a' / 'b.json').read_text(encoding='utf-8')), {'x': 1})


if __name__ == '__main__':
    unittest.main()
