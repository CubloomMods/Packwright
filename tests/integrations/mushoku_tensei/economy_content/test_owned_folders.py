import tempfile
import unittest
from pathlib import Path

from packwright.integrations.mushoku_tensei.economy_content.owned_folders import clear


class OwnedFoldersTests(unittest.TestCase):
    """Method clear behaves correctly"""

    def test_removes_old_output_and_leaves_hand_made_files(self) -> None:
        with tempfile.TemporaryDirectory() as scratch:
            old = Path(scratch) / 'config' / 'equivalent_access' / 'bestiary' / 'gone.json'
            kept = Path(scratch) / 'config' / 'equivalent_access-server.toml'
            for file in (old, kept):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('', encoding='utf-8')
            clear(Path(scratch))
            self.assertEqual((old.exists(), kept.exists()), (False, True))


if __name__ == '__main__':
    unittest.main()
