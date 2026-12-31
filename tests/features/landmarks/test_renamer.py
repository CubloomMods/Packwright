import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.renamer import Renamer


class RenamerTests(unittest.TestCase):
    """Class Renamer behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.old_copy = Path(folder.name) / 'inn.json'
        self.old_copy.write_bytes(b'x')
        self.places = Mock(**{'ids.return_value': ['church', 'inn']})
        self.layout = Mock(**{'present.return_value': {self.old_copy: 'inn'}})

    def test_rename_renames_the_source_and_removes_the_old_copy(self) -> None:
        Renamer(self.places, self.layout, []).rename('inn', 'tavern')
        self.places.rename.assert_called_once_with('inn', 'tavern')
        self.assertFalse(self.old_copy.exists())

    def test_rename_refuses_and_changes_nothing(self) -> None:
        cases = (('none', 'tavern', []), ('inn', 'church', []), ('inn', 'Big Inn', []), ('inn', 'tavern', ['inn']))
        for old, new, released in cases:
            with self.assertRaises(InvalidDataError):
                Renamer(self.places, self.layout, released).rename(old, new)
        self.places.rename.assert_not_called()
        self.assertTrue(self.old_copy.exists())


if __name__ == '__main__':
    unittest.main()
