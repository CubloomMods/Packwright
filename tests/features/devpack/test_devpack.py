import json
import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import DevpackError
from packwright.features.devpack.devpack import Devpack


class DevpackTests(unittest.TestCase):
    """Class Devpack behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve() / 'devpack'
        self.write('devpack.json', {'minecraft': '1.21.1', 'loader': '21.1.1'})

    def write(self, relative: str, content: object) -> None:
        """A JSON file of the scratch devpack."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')

    def load(self) -> Devpack:
        """The scratch devpack."""
        return Devpack.load(self.root)

    def test_find_accepts_the_folder_or_the_repository_above_it(self) -> None:
        self.assertEqual(Devpack.find(self.root), self.root)
        self.assertEqual(Devpack.find(self.root.parent), self.root)

    def test_find_without_a_devpack_is_refused(self) -> None:
        with self.assertRaises(DevpackError):
            Devpack.find(self.root / 'nowhere')

    def test_load_reads_projects_from_the_devpack_folder(self) -> None:
        project = {'path': '..', 'task': 'jar', 'jar': 'build/libs/*.jar'}
        self.write('devpack.json', {'minecraft': '1.21.1', 'loader': '21.1.1', 'projects': {'a': project}})
        self.assertEqual(self.load().project('a').path, self.root.parent)

    def test_load_refuses_a_missing_setting_and_broken_json(self) -> None:
        for content in ({'minecraft': '1.21.1'}, '{', '[]'):
            with self.subTest(content=content):
                self.write('devpack.json', content)
                with self.assertRaises(DevpackError):
                    self.load()

    def test_project_unknown_is_refused(self) -> None:
        with self.assertRaisesRegex(DevpackError, 'ghost'):
            self.load().project('ghost')

    def test_flavour_adds_what_it_extends_first_without_repeats(self) -> None:
        self.write('flavours/base.json', {'mods': ['a', 'b'], 'with': ['x']})
        self.write('flavours/more.json', {'extends': 'base', 'mods': ['b', 'c']})
        flavour = self.load().flavour('more')
        self.assertEqual((flavour.mods, flavour.projects, flavour.pack), (('a', 'b', 'c'), ('x',), None))

    def test_flavour_can_start_from_a_modpack(self) -> None:
        self.write('packwright.json', {})
        self.write('flavours/pack.json', {'extends': '.'})
        self.write('flavours/child.json', {'extends': 'pack'})
        self.assertEqual(self.load().flavour('child').pack, self.root)

    def test_flavour_copies_overrides_of_the_base_before_its_own(self) -> None:
        self.write('flavours/base.json', {})
        self.write('flavours/more.json', {'extends': 'base'})
        self.write('overrides/base/a.txt', 'a')
        self.write('overrides/more/b.txt', 'b')
        overrides = self.load().flavour('more').overrides
        self.assertEqual([folder.name for folder in overrides], ['base', 'more'])

    def test_flavour_name_that_leads_elsewhere_is_refused(self) -> None:
        self.write('outside.json', {})
        self.write('flavours/up.json', {'extends': '../outside'})
        for name in ('../outside', str(self.root / 'outside'), 'up'):
            with self.subTest(name=name), self.assertRaises(DevpackError):
                self.load().flavour(name)

    def test_flavour_refuses_what_cannot_be_read(self) -> None:
        self.write('flavours/loop.json', {'extends': 'back'})
        self.write('flavours/back.json', {'extends': 'loop'})
        self.write('flavours/twice.json', {'mods': ['a', 'a']})
        self.write('flavours/typo.json', {'mod': []})
        self.write('flavours/text.json', {'mods': 'a'})
        self.write('flavours/orphan.json', {'extends': 'ghost'})
        for name in ('loop', 'twice', 'typo', 'text', 'orphan', 'ghost'):
            with self.subTest(name=name), self.assertRaises(DevpackError):
                self.load().flavour(name)


if __name__ == '__main__':
    unittest.main()
