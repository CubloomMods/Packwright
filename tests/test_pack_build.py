import tempfile
import unittest
from pathlib import Path
from unittest import mock

from packwright.pack_build import run_build
from packwright.shared.pack_config import PackConfig


class PackBuildTests(unittest.TestCase):
    """Method run_build behaves correctly"""

    def build(self, folders: tuple[str, ...], landmarks: dict) -> list[str]:
        """The kinds built for a pack with these content folders, in order."""
        order = mock.Mock()
        order.quests.return_value = order.economy.return_value = ''
        with (
            tempfile.TemporaryDirectory() as root,
            mock.patch('packwright.pack_build.run_landmarks', order.places),
            mock.patch('packwright.pack_build.build_quests', order.quests),
            mock.patch('packwright.pack_build.build_economy', order.economy),
        ):
            for folder in folders:
                (Path(root) / folder).mkdir(parents=True)
            run_build(PackConfig(root, 'p', 'p', '1', landmarks=landmarks))
        return [name for name, _, _ in order.mock_calls]

    def test_places_come_first_then_quests_then_economy(self) -> None:
        built = self.build(('content/quests', 'content/economy'), {'places': 'places'})
        self.assertEqual(built, ['places', 'quests', 'economy'])

    def test_a_pack_without_content_builds_nothing(self) -> None:
        self.assertEqual(self.build((), {}), [])


if __name__ == '__main__':
    unittest.main()
