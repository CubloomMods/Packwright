import unittest

from packwright.core.errors import ConfigError
from packwright.features.landmarks.landmark_settings import LandmarkSettings


class LandmarkSettingsTests(unittest.TestCase):
    """Class LandmarkSettings behaves correctly"""

    def test_parse_fills_the_optional_lists(self) -> None:
        settings = LandmarkSettings.parse({'places': 'p', 'monsterRadius': 48, 'margin': 2})
        self.assertEqual((settings.replaceable, settings.released, settings.mentions), ((), (), ()))

    def test_parse_rejects_missing_and_unknown_keys(self) -> None:
        for data in ({}, {'places': 'p', 'monsterRadius': 1, 'margin': 1, 'colour': 2}):
            with self.assertRaises(ConfigError):
                LandmarkSettings.parse(data)

    def test_parse_rejects_a_text_where_a_list_belongs(self) -> None:
        with self.assertRaises(ConfigError):
            LandmarkSettings.parse({'places': 'p', 'monsterRadius': 1, 'margin': 1, 'released': 'inn'})


if __name__ == '__main__':
    unittest.main()
