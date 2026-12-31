import tempfile
import unittest
from pathlib import Path

from packwright.features.landmarks.mentions import files_mentioning


class MentionsTests(unittest.TestCase):
    """Method files_mentioning() behaves correctly"""

    def test_files_mentioning_finds_the_whole_id_in_text_files(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'a.py').write_text("PLACE = 'steadings:inn'", encoding='utf-8')
            (root / 'b.py').write_text('winner', encoding='utf-8')
            (root / 'c.bin').write_bytes(b'\xff\xfeinn')
            self.assertEqual(files_mentioning([root], 'inn'), [root / 'a.py'])


if __name__ == '__main__':
    unittest.main()
