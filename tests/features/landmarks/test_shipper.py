import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.shipper import Shipper


class ShipperTests(unittest.TestCase):
    """Class Shipper behaves correctly"""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def shipper(self, wanted: dict, present: dict) -> Shipper:
        """A shipper for one place, `a`, whose layout answers with the given files."""
        places = Mock(**{'ids.return_value': ['a']})
        layout = Mock(**{'wanted.side_effect': wanted.__getitem__, 'present.return_value': present})
        return Shipper(places, layout)

    def test_ship_writes_new_files_and_returns_them(self) -> None:
        path = self.folder / 'pack' / 'a.json'
        self.assertEqual(self.shipper({'a': {path: b'x'}}, {}).ship(), [path])
        self.assertEqual(path.read_bytes(), b'x')

    def test_ship_leaves_a_file_that_differs_only_in_line_endings(self) -> None:
        path = self.folder / 'a.json'
        path.write_bytes(b'1\r\n2')
        self.assertEqual(self.shipper({'a': {path: b'1\n2'}}, {path: 'a'}).ship(), [])
        self.assertEqual(path.read_bytes(), b'1\r\n2')

    def test_ship_removes_a_file_the_place_no_longer_has(self) -> None:
        old = self.folder / 'old.json'
        old.write_bytes(b'x')
        self.assertEqual(self.shipper({'a': {}}, {old: 'a'}).ship(), [old])
        self.assertFalse(old.exists())

    def test_ship_refuses_a_shipped_place_with_no_source_and_writes_nothing(self) -> None:
        other = self.folder / 'gone.json'
        other.write_bytes(b'x')
        new = self.folder / 'a.json'
        with self.assertRaises(InvalidDataError):
            self.shipper({'a': {new: b'y'}}, {other: 'gone'}).ship()
        self.assertTrue(other.exists())
        self.assertFalse(new.exists())


if __name__ == '__main__':
    unittest.main()
