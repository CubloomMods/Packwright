import tempfile
import unittest
from pathlib import Path

from packwright.features.quests import art


class ArtTests(unittest.TestCase):
    """Class Art behaves correctly"""

    def test_painting_is_deterministic_and_stale_art_is_cleared(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            art.paint('demo', 7, 7, (10, 20, 30), out)
            first = (out / 'bg_demo.png').read_bytes()
            art.paint('demo', 7, 7, (10, 20, 30), out)
            self.assertEqual(first, (out / 'bg_demo.png').read_bytes())
            (out / 'keep.png').write_bytes(b'x')
            art.clear_stale(out)
            self.assertFalse((out / 'bg_demo.png').exists())
            self.assertTrue((out / 'keep.png').exists(), 'only bg_*.png belongs to the generator')


if __name__ == '__main__':
    unittest.main()
