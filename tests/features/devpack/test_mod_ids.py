import tempfile
import unittest
import zipfile
from pathlib import Path

from packwright.features.devpack.mod_ids import mod_ids


class ModIdsTests(unittest.TestCase):
    """Class ModIds behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.jar = Path(scratch.name) / 'a.jar'

    def write(self, name: str, content: str) -> None:
        """A jar with one file."""
        with zipfile.ZipFile(self.jar, 'w') as archive:
            archive.writestr(name, content)

    def test_mod_ids_reads_every_mod_of_the_jar(self) -> None:
        self.write('META-INF/neoforge.mods.toml', '[[mods]]\nmodId = "a"\n[[mods]]\nmodId = "b"\n')
        self.assertEqual(mod_ids(self.jar), {'a', 'b'})

    def test_mod_ids_of_a_jar_without_or_with_broken_metadata_is_empty(self) -> None:
        for name, content in (('other.txt', ''), ('META-INF/neoforge.mods.toml', '[[')):
            with self.subTest(name=name):
                self.write(name, content)
                self.assertEqual(mod_ids(self.jar), set())

    def test_mod_ids_of_what_is_no_jar_is_empty(self) -> None:
        self.jar.write_text('no', encoding='utf-8')
        self.assertEqual(mod_ids(self.jar), set())


if __name__ == '__main__':
    unittest.main()
