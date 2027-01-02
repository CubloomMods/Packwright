import tempfile
import unittest
from pathlib import Path
from unittest import mock

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content import economy_build
from packwright.shared.pack_config import PackConfig


class EconomyBuildTests(unittest.TestCase):
    """Class EconomyBuild behaves correctly"""

    def test_build_economy_keeps_the_last_build_when_the_content_has_a_mistake(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'data').mkdir()
            for name in ('spells.json', 'spell_names.json'):
                (root / 'data' / name).write_text('[]', encoding='utf-8')
            last = root / 'pack/overrides/config/equivalent_access/skills/old.json'
            last.parent.mkdir(parents=True)
            last.write_text('{}', encoding='utf-8')
            steps = (
                'read_json',
                'item_values',
                'school_files',
                'pictures',
                'compass_file',
                'bestiary_files',
                'creatures',
                'stories',
                'stories_file',
                'taught',
                'skill_icons',
            )
            patches = {step: mock.DEFAULT for step in steps}
            failing = mock.patch.object(economy_build, 'rewards', side_effect=ContentError('a mistake'))
            with mock.patch.multiple(economy_build, **patches), failing, self.assertRaises(ContentError):
                economy_build.build_economy(PackConfig(str(root), 'p', 'p', '1'))
            self.assertTrue(last.is_file())


if __name__ == '__main__':
    unittest.main()
