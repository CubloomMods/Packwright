import tempfile
import unittest
from pathlib import Path

from packwright.core.content_error import ContentError
from packwright.core.content_file import read_json


class ContentFileTests(unittest.TestCase):
    """Method read_json behaves correctly"""

    def read(self, text: str | None) -> dict:
        """Reads a scratch file holding `text`, or none at all."""
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'a.json'
            if text is not None:
                file.write_text(text, encoding='utf-8')
            return read_json(file)

    def test_returns_the_object(self) -> None:
        self.assertEqual(self.read('{"a": 1}'), {'a': 1})

    def test_refuses_a_missing_broken_or_wrong_file(self) -> None:
        for text in (None, '{', '[1]'):
            with self.subTest(text=text), self.assertRaises(ContentError):
                self.read(text)


if __name__ == '__main__':
    unittest.main()
